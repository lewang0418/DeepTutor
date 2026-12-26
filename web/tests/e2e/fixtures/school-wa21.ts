import { performance } from 'node:perf_hooks'
import type { Page, Request, Response } from '@playwright/test'

/**
 * One WA21 trial. Use a signed-in parent page with an active assessment for each
 * listed child. The caller runs and records 20 trials separately per workload.
 * This helper never seeds data, intercepts a request or discards a slow timing.
 */
export async function measureDashboard(
  page: Page,
  expectedNames: readonly string[],
  timeoutMs = 10000
): Promise<number> {
  if (!expectedNames.length || new Set(expectedNames).size !== expectedNames.length)
    throw new Error('WA21 requires the distinct usernames of all reportable children')
  const failures: string[] = []
  const cancelled = new Map<string, number>()
  const completed = new Set<string>()
  const isSchool = (url: string) => new URL(url).pathname.startsWith('/api/school/')
  function onResponse(response: Response) {
    if (isSchool(response.url()) && response.status() >= 400)
      failures.push('HTTP ' + response.status())
  }
  function onError() {
    failures.push('page error')
  }
  function onFailed(request: Request) {
    if (!isSchool(request.url())) return
    // React Strict Mode intentionally cancels the setup GET when remounting.
    // Count it as superseded only if the identical GET finishes in this trial.
    if (request.method() === 'GET' && request.failure()?.errorText === 'net::ERR_ABORTED') {
      cancelled.set(request.url(), (cancelled.get(request.url()) ?? 0) + 1)
    } else failures.push('request failed')
  }
  function onFinished(request: Request) {
    if (isSchool(request.url()) && request.method() === 'GET') completed.add(request.url())
  }
  page.on('response', onResponse)
  page.on('requestfinished', onFinished)
  page.on('pageerror', onError)
  page.on('requestfailed', onFailed)
  const start = performance.now()
  const remaining = () => Math.max(1, Math.ceil(timeoutMs - (performance.now() - start)))
  try {
    await page.goto('/school/parent', { waitUntil: 'commit', timeout: remaining() })
    const painted = await page.waitForFunction(
      names => {
        const cards = Array.from(document.querySelectorAll<HTMLElement>('[data-school-report]'))
        if (cards.some(card => card.querySelector('[role=alert]'))) return 'failed'
        if (cards.length !== names.length) return false
        for (const name of names) {
          const card = cards.find(
            node => node.querySelector('[data-school-child]')?.textContent?.trim() === name
          )
          const result = card?.querySelector<HTMLElement>('[data-school-result=confirmed]')
          if (!result || result.querySelectorAll('dd').length < 2) return false
          const rect = result.getBoundingClientRect()
          if (
            rect.width <= 0 ||
            rect.height <= 0 ||
            rect.top < 0 ||
            rect.bottom > window.innerHeight ||
            rect.left < 0 ||
            rect.right > window.innerWidth ||
            getComputedStyle(result).visibility !== 'visible'
          )
            return false
        }
        return 'visible'
      },
      [...expectedNames],
      { timeout: remaining(), polling: 'raf' }
    )
    if ((await painted.jsonValue()) !== 'visible') failures.push('unavailable report')
    // A second frame crosses a paint opportunity for the confirmed results.
    await page.waitForFunction(
      () => new Promise<boolean>(resolve => requestAnimationFrame(() => resolve(true))),
      undefined,
      { timeout: remaining() }
    )
    const elapsed = performance.now() - start
    for (const [url, count] of cancelled) {
      if (count !== 1 || !completed.has(url)) failures.push('unresolved cancellation')
    }
    if (elapsed > timeoutMs) failures.push('timeout')
    if (failures.length) throw new Error('WA21 failed: ' + failures.join(', '))
    return elapsed
  } finally {
    page.off('response', onResponse)
    page.off('requestfinished', onFinished)
    page.off('pageerror', onError)
    page.off('requestfailed', onFailed)
  }
}
