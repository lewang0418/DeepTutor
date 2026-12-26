import { expect, test, type Page } from '@playwright/test'
import { sourceModuleInventory } from './fixtures/modules'

async function setup(page: Page, layout: string, theme: string, denied = false) {
  await page.addInitScript(
    ({ layout, theme }) => {
      localStorage.setItem('deeptutor.ui-layout', layout)
      localStorage.setItem('deeptutor-theme', theme)
    },
    { layout, theme }
  )
  await page.route('**/api/**', route => {
    const path = new URL(route.request().url()).pathname
    const json = (value: unknown) => route.fulfill({ json: value })
    if (path === '/api/modules') return json(sourceModuleInventory)
    if (path === '/api/auth/status')
      return json({
        enabled: true,
        authenticated: true,
        user_id: 'a',
        username: 'emma',
        role: 'user',
        preset: 'learner',
        learning_policy: {
          age_band: '9-12',
          locked_persona: 'teacher',
          allowed_capabilities: ['chat', 'immersive_reading'],
          default_capability: 'immersive_reading',
          allowed_surfaces: ['chat', 'reading'],
        },
      })
    if (path === '/api/settings/ui') return json({ language: 'en', theme, ui_layout: layout })
    if (path === '/api/school/me/today')
      return denied ? route.fulfill({ status: 403, json: {} }) : json({ assignments: [] })
    if (path === '/api/dashboard/learning-index')
      return json({
        sources: { mastery: [], books: [], practice: [], watching: [], reading: [] },
        failed: [],
      })
    if (path === '/api/workspaces') return json({ workspaces: [], active_workspace_id: '' })
    if (path === '/api/sessions') return json({ sessions: [] })
    if (path === '/api/system/status') return json({ backend: { status: 'online' } })
    return route.fulfill({ status: 404, json: {} })
  })
}

for (const layout of ['classic', 'modern']) {
  for (const theme of ['light', 'dark']) {
    test(`School Today in ${layout} ${theme}`, async ({ page }) => {
      test.setTimeout(90000)
      await setup(page, layout, theme)
      await page.setViewportSize({ width: 1440, height: 900 })
      await page.goto('/learning', { waitUntil: 'domcontentloaded' })
      const link = page.locator("[data-desktop-sidebar] a[href='/school']")
      await expect(link).toBeVisible({ timeout: 30000 })
      expect((await link.boundingBox())!.height).toBeGreaterThanOrEqual(44)
      expect((await link.boundingBox())!.width).toBeGreaterThanOrEqual(44)
      await link.click()
      await expect(page).toHaveURL(/\/school\/today/)
      expect(new URL(page.url()).searchParams.get('dt_workspace')).toBe('')
      await expect(page.getByRole('heading', { name: 'Tänään' })).toBeVisible()
      await expect(page.locator('html')).toHaveAttribute('data-ui-layout', layout)
      expect(await page.locator('html').evaluate(el => el.classList.contains('dark'))).toBe(
        theme === 'dark'
      )
      if (layout === 'modern') {
        const crumb = page.getByRole('button', { name: 'School Learning', exact: true })
        await expect(crumb).toBeVisible()
        expect((await crumb.boundingBox())!.height).toBeGreaterThanOrEqual(44)
      }
      await expect(page.getByText('Configure in Settings')).toHaveCount(0)
      const toggle = page.getByRole('button', { name: 'English', exact: true })
      await expect(page.getByText('Sinulla ei ole vielä tehtäviä.')).toBeVisible()
      let requests = 0
      page.on('request', request => {
        if (request.url().includes('/api/school/me/today')) requests++
      })
      await toggle.focus()
      const refreshed = page.waitForResponse(response =>
        response.url().includes('/api/school/me/today')
      )
      await page.evaluate(() => window.dispatchEvent(new Event('focus')))
      await refreshed
      await expect(toggle).toBeFocused()
      expect(requests).toBe(1)

      for (const width of [1440, 820, 390]) {
        await page.setViewportSize({ width, height: 900 })
        for (const size of ['100%', '200%']) {
          await page.locator('html').evaluate((el, size) => {
            el.style.fontSize = size
          }, size)
          const targets = page.locator(
            '[data-desktop-sidebar] :is(button,a,select,input):visible, main :is(button,a,select,input):visible'
          )
          // Wait for sidebar transitions after each viewport and font change.
          await expect
            .poll(() =>
              targets.evaluateAll(nodes =>
                nodes
                  .filter(node => {
                    const box = node.getBoundingClientRect()
                    return box.width < 44 || box.height < 44
                  })
                  .map(node => node.outerHTML.slice(0, 100))
              )
            )
            .toEqual([])
          await expect(toggle).toBeInViewport()
          expect((await toggle.boundingBox())!.width).toBeGreaterThanOrEqual(44)
          expect((await toggle.boundingBox())!.height).toBeGreaterThanOrEqual(44)
          expect(
            await page.locator('section[lang]').evaluate(el => el.scrollWidth <= el.clientWidth)
          ).toBe(true)
        }
      }
      const open = page.getByRole('button', { name: 'Open navigation' })
      await expect(open).toBeVisible()
      expect((await open.boundingBox())!.height).toBeGreaterThanOrEqual(44)
      await open.click()
      await expect(link).toBeInViewport()
      await page.keyboard.press('Escape')
      await open.focus()
      await page.keyboard.press('Tab')
      // The workspace logo precedes the first control inside Today.
      await page.keyboard.press('Tab')
      await expect(toggle).toBeFocused()
      await page.keyboard.press('Enter')
      await expect(page.getByText('You have no assignments yet.')).toBeVisible()
      await expect(page.locator('main textarea')).toHaveCount(0)
    })
  }
}

test('a rejected direct visit never exposes Today', async ({ page }) => {
  await setup(page, 'modern', 'light', true)
  await page.goto('/school/today')
  await expect(page.getByText('Koulutehtävät eivät ole käytettävissä.')).toBeVisible()
  await expect(page.locator("a[href='/school']")).toHaveCount(0)
  await expect(page.getByText('Sinulla ei ole vielä tehtäviä.')).toHaveCount(0)
})

test('revoked learner access clears Today on an account change', async ({ page }) => {
  await setup(page, 'modern', 'light')
  await page.goto('/school/today')
  await expect(page.getByText('Sinulla ei ole vielä tehtäviä.')).toBeVisible()
  await page.route('**/api/auth/status**', route =>
    route.fulfill({
      json: { enabled: true, authenticated: false },
    })
  )
  await page.evaluate(() =>
    window.dispatchEvent(
      new StorageEvent('storage', {
        key: 'deeptutor.authBoundary',
      })
    )
  )
  await expect(page.getByText('Koulutehtävät eivät ole käytettävissä.')).toBeVisible()
  await expect(page.locator("a[href='/school']")).toHaveCount(0)
})

test('disabled school module hides navigation and blocks a direct visit', async ({ page }) => {
  await setup(page, 'classic', 'light')
  await page.route('**/api/modules**', route =>
    route.fulfill({
      json: {
        modules: sourceModuleInventory.modules.map(m =>
          m.id === 'school-learning' ? { ...m, enabled: false } : m
        ),
      },
    })
  )
  await page.goto('/school/today')
  await expect(page.getByText('This module is not installed or is disabled.')).toBeVisible()
  await expect(page.locator("a[href='/school']")).toHaveCount(0)
})

test('a late response cannot restore a previous learner after sign-out', async ({ page }) => {
  await setup(page, 'modern', 'light')
  let release!: () => void
  const pause = new Promise<void>(resolve => {
    release = resolve
  })
  await page.route('**/api/school/me/today**', async route => {
    await pause
    await route.fulfill({ json: { assignments: [] } })
  })
  const pending = page.waitForRequest(request => request.url().includes('/api/school/me/today'))
  await page.goto('/school/today', { waitUntil: 'domcontentloaded' })
  await pending
  await expect(page.getByText('Ladataan…')).toBeVisible()
  await page.route('**/api/auth/status**', route =>
    route.fulfill({ json: { enabled: true, authenticated: false } })
  )
  const aborted = page.waitForEvent('requestfailed', request =>
    request.url().includes('/api/school/me/today')
  )
  await page.evaluate(() =>
    window.dispatchEvent(new StorageEvent('storage', { key: 'deeptutor.authBoundary' }))
  )
  await expect(page.getByText('Koulutehtävät eivät ole käytettävissä.')).toBeVisible()
  release()
  await aborted
  await expect(page.locator("a[href='/school']")).toHaveCount(0)
  await expect(page.getByText('Sinulla ei ole vielä tehtäviä.')).toHaveCount(0)
})

test('retrying the module inventory recovers both Today and its navigation', async ({ page }) => {
  await setup(page, 'modern', 'light')
  let failed = true
  await page.route('**/api/modules**', route =>
    failed
      ? route.fulfill({ status: 503, json: {} })
      : route.fulfill({ json: sourceModuleInventory })
  )
  await page.goto('/school/today')
  const retry = page.getByRole('button', { name: 'Retry', exact: true })
  await expect(retry).toBeVisible()
  await expect(page.locator("a[href='/school']")).toHaveCount(0)
  failed = false
  await retry.click()
  await expect(page.getByText('Sinulla ei ole vielä tehtäviä.')).toBeVisible()
  await expect(page.locator("a[href='/school']")).toBeVisible()
})

for (const layout of ['classic', 'modern']) {
  test(`only an authorised parent can open the empty child list in ${layout}`, async ({ page }) => {
    await setup(page, layout, 'light')
    await page.route('**/api/auth/status**', r =>
      r.fulfill({
        json: {
          enabled: true,
          authenticated: true,
          user_id: 'parent',
          username: 'alex',
          role: 'user',
          preset: 'standard',
        },
      })
    )
    let granted = true
    await page.route('**/api/school/me/access**', r =>
      granted
        ? r.fulfill({ json: { portal: 'parent', user_id: 'parent', revision: 'a' } })
        : r.fulfill({ status: 403, json: {} })
    )
    await page.route('**/api/school/students**', r => r.fulfill({ json: [] }))
    await page.goto('/school')
    await expect(page.getByRole('heading', { name: 'My children' })).toBeVisible()
    await expect(page).toHaveURL(/\/school\/parent/)
    await expect(page.getByRole('heading', { name: 'Tänään' })).toHaveCount(0)
    granted = false
    await page.evaluate(() => window.dispatchEvent(new Event('focus')))
    await expect(page.getByRole('heading', { name: 'My children' })).toHaveCount(0)
    await expect(page.locator("a[href='/school']")).toHaveCount(0)
  })
}

test('linking only the selected child and permission does not silently grant the others', async ({
  page,
}) => {
  await setup(page, 'modern', 'light')
  await page.route('**/api/auth/status**', r =>
    r.fulfill({
      json: {
        enabled: true,
        authenticated: true,
        user_id: 'admin',
        username: 'root',
        role: 'admin',
        preset: 'standard',
      },
    })
  )
  await page.route('**/api/school/me/access**', r =>
    r.fulfill({ json: { portal: 'admin', user_id: 'admin', revision: '' } })
  )
  const accounts = [
    { user_id: 'p', name: 'Alex', parent: true, learner: false },
    { user_id: 's', name: 'Emma', parent: false, learner: true },
  ]
  await page.route('**/api/school/admin/accounts**', r => r.fulfill({ json: accounts }))
  await page.route('**/api/school/admin/links**', r => r.fulfill({ json: [] }))
  await page.goto('/school/admin')
  await page.getByRole('combobox', { name: 'Parent', exact: true }).selectOption('p')
  await page.getByRole('combobox', { name: 'Child', exact: true }).selectOption('s')
  await page.getByRole('checkbox', { name: 'Edit learning preferences' }).check()
  const sent = page.waitForRequest(r => r.method() === 'PUT' && r.url().includes('/links/p/s'))
  await page.getByRole('button', { name: 'Save changes' }).click()
  expect((await sent).postDataJSON()).toEqual({ permissions: ['manage_learning_profile'] })
})

test('preferences keep valid values and focus the invalid field', async ({ page }) => {
  await setup(page, 'classic', 'dark')
  await page.route('**/api/auth/status**', r =>
    r.fulfill({
      json: {
        enabled: true,
        authenticated: true,
        user_id: 'parent',
        username: 'alex',
        role: 'user',
        preset: 'standard',
      },
    })
  )
  await page.route('**/api/school/me/access**', r =>
    r.fulfill({ json: { portal: 'parent', user_id: 'parent', revision: 'a' } })
  )
  await page.route('**/api/school/students/emma**', r =>
    r.fulfill({
      json: {
        name: 'Emma',
        student_id: 'emma',
        permissions: ['manage_learning_profile', 'manage_learning_time'],
      },
    })
  )
  await page.route('**/api/school/students/emma/preferences**', r =>
    r.fulfill({
      json: {
        age: 10,
        grade: 4,
        language: 'fi',
        english: true,
        daily_minutes: 15,
        objective: 'Murtoluvut',
        diagram: false,
      },
    })
  )
  await page.goto('/school/parent/students/emma')
  const age = page.getByLabel('Age in years')
  await age.fill('0')
  await page.getByLabel('Learning objective').fill('Puolikas')
  await page.getByRole('button', { name: 'Save changes' }).click()
  await expect(age).toBeFocused()
  await expect(age).toHaveAttribute('aria-invalid', 'true')
  await expect(page.getByLabel('Learning objective')).toHaveValue('Puolikas')
  await expect(page.getByText('External processing')).toHaveCount(0)
})

async function protectedProfile(page: Page) {
  await setup(page, 'modern', 'light')
  await page.route('**/api/auth/status**', r =>
    r.fulfill({
      json: {
        enabled: true,
        authenticated: true,
        user_id: 'parent',
        username: 'alex',
        role: 'user',
        preset: 'standard',
      },
    })
  )
  await page.route('**/api/school/me/access**', r =>
    r.fulfill({ json: { portal: 'parent', user_id: 'parent', revision: 'a' } })
  )
  await page.route('**/api/school/students/child**', r =>
    r.fulfill({
      json: {
        name: 'Protected Learner',
        student_id: 'child',
        permissions: ['manage_student_data'],
      },
    })
  )
  const data = {
    previous: null as null | string,
    pending: false,
    preferences: {
      grade: 4,
      age: 10,
      language: 'fi',
      objective: 'private-goal',
      english: false,
      diagram: false,
      daily_minutes: null,
    },
    events: [
      {
        category: 'progress',
        event_id: '1',
        value: 'private-record',
        occurred_at: '2026-03-20T10:00:00Z',
      },
    ],
  }
  let deletes = 0
  await page.route('**/api/school/students/child/data**', r => {
    if (r.request().method() === 'DELETE') {
      deletes++
      data.previous = '2026-03-21T11:00:00Z'
      data.events = []
    }
    return r.fulfill({ json: data })
  })
  await page.goto('/school/parent/students/child')
  await expect(page.getByRole('heading', { name: 'Protected Learner' })).toBeVisible()
  return () => deletes
}

test('inspect and remove for one learner, cancel is safe and the provider caveat remains visible', async ({
  page,
}) => {
  const deletes = await protectedProfile(page)
  await page.getByText('Stored school data', { exact: true }).click()
  await expect(page.getByText(/private-record/)).toBeVisible()
  const trigger = page.getByRole('button', { name: 'Delete school data' })
  await trigger.click()
  await expect(page.getByRole('alertdialog')).toHaveAccessibleName(
    'Delete school data for Protected Learner?'
  )
  await expect(page.getByRole('button', { name: 'Cancel' })).toBeFocused()
  await page.keyboard.press('Escape')
  await expect(trigger).toBeFocused()
  expect(deletes()).toBe(0)
  await trigger.click()
  await page.getByRole('button', { name: 'Delete from this server' }).click()
  await expect(page.getByText(/School data removed from this server on/)).toBeVisible()
  await expect(page.getByText(/Deletion of copies held by providers is unconfirmed/)).toBeVisible()
  expect(deletes()).toBe(1)
  await page.getByText('Stored school data', { exact: true }).click()
  await expect(page.getByText(/private-record/)).toHaveCount(0)
  await page.getByRole('button', { name: 'Suomi', exact: true }).click()
  await expect(page.getByText('Tallennetut koulutiedot')).toBeVisible()
})

test('restoring a frozen parent page after account change cannot reveal earlier content', async ({
  page,
}) => {
  await protectedProfile(page)
  await page.getByText('Stored school data', { exact: true }).click()
  await expect(page.getByText(/private-record/)).toBeVisible()
  await expect(page.locator('meta[name=robots]').last()).toHaveAttribute('content', /noindex/)
  const persisted = await page.evaluate(() => JSON.stringify([localStorage, sessionStorage]))
  expect(persisted).not.toMatch(/Protected Learner|private-goal|private-record/)
  const retained = await page.evaluate(() => {
    window.dispatchEvent(new PageTransitionEvent('pagehide', { persisted: true }))
    return document.body.textContent
  })
  expect(retained).not.toMatch(/private-record|Protected Learner/)
  await page.route('**/api/auth/status**', r =>
    r.fulfill({
      json: {
        enabled: true,
        authenticated: true,
        user_id: 'sibling',
        username: 'lee',
        role: 'user',
        preset: 'learner',
      },
    })
  )
  await page.evaluate(() =>
    window.dispatchEvent(new PageTransitionEvent('pageshow', { persisted: true }))
  )
  await expect(page.getByRole('heading', { name: 'Tänään' })).toBeVisible()
  await expect(page.getByText('Protected Learner')).toHaveCount(0)
  await page.goto('/school/parent/students/child')
  await expect(page.getByRole('heading', { name: 'Tänään' })).toBeVisible()
  await page.reload()
  await expect(page.getByRole('heading', { name: 'Tänään' })).toBeVisible()
  await expect(page.getByText('Protected Learner')).toHaveCount(0)
})
