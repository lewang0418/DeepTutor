import { expect, test } from '@playwright/test'
import { sampleAwards } from '../fixtures/school-achievements'
import { checkReportLayout, setupSchoolReport } from './fixtures/school-results'

for (const [layout, theme] of [
  ['classic', 'dark'],
  ['modern', 'light'],
]) {
  test(`Learner achievement history in ${layout} ${theme} with reduced motion`, async ({
    page,
  }) => {
    test.setTimeout(90000)
    await setupSchoolReport(page, 'learner', layout, theme)
    await page.emulateMedia({ reducedMotion: 'reduce' })
    await page.route('**/api/school/me/achievements**', route => {
      expect(route.request().method()).toBe('GET')
      expect(new URL(route.request().url()).searchParams.has('student')).toBe(false)
      return route.fulfill({ json: sampleAwards })
    })
    await page.goto('/school/achievements?student=another', { waitUntil: 'domcontentloaded' })
    const badge = page.getByRole('article').filter({ hasText: 'Perustelin korjaukseni' })
    await expect(badge).toBeVisible({ timeout: 30000 })
    await expect(badge).toContainText('samankokoisten kokonaisten')
    await expect(badge).not.toContainText('XP')
    await expect(page.getByText('Ratkaisin itse')).toBeVisible()
    await expect(page.locator('.school-page')).not.toContainText('+10 XP')
    await expect(page.locator('.school-page')).not.toContainText(/kiire|putki|menetät/i)
    await page.screenshot({ path: test.info().outputPath('achievements.png') })
    const link = page.getByRole('link', { name: 'Tänään' })
    await link.focus()
    await checkReportLayout(page)
    await expect(link).toBeFocused()
    await page.keyboard.press('Enter')
    await expect(page).toHaveURL(/\/school\/today/)
  })
}

test('Shared device changes clear awards even on a copied route', async ({ page }) => {
  test.setTimeout(90000)
  await setupSchoolReport(page, 'learner', 'modern', 'dark')
  let sibling = false
  await page.route('**/api/school/me/achievements**', route =>
    route.fulfill({ json: sibling ? { recording: true, total_xp: 0, awards: [] } : sampleAwards })
  )
  await page.goto('/school/achievements?student=emma')
  const badge = page.getByText('Perustelin korjaukseni')
  await expect(badge).toBeVisible({ timeout: 30000 })
  sibling = true
  await page.route('**/api/auth/status**', route =>
    route.fulfill({
      json: {
        enabled: true,
        authenticated: true,
        user_id: 'lee',
        username: 'lee',
        role: 'user',
        preset: 'learner',
        learning_policy: {
          age_band: '9-12',
          locked_persona: 'teacher',
          allowed_capabilities: ['chat', 'immersive_reading'],
          default_capability: 'immersive_reading',
          allowed_surfaces: ['chat', 'reading'],
        },
      },
    })
  )
  await page.evaluate(() =>
    window.dispatchEvent(new StorageEvent('storage', { key: 'deeptutor.authBoundary' }))
  )
  await expect(page.getByText('Täällä näet saavutuksesi ja miten ansaitsit ne.')).toBeVisible()
  await expect(badge).toHaveCount(0)
  await page.reload()
  await expect(page.getByText('0 XP')).toBeVisible()
  await expect(badge).toHaveCount(0)
  await expect(page.getByText(sampleAwards.awards[0].goal)).toHaveCount(0)
})

test('An unavailable reward view always leaves a way back to today', async ({ page }) => {
  await setupSchoolReport(page, 'learner', 'classic', 'light')
  await page.route('**/api/school/me/achievements**', route =>
    route.fulfill({ status: 503, json: {} })
  )
  await page.goto('/school/achievements')
  await expect(page.getByRole('button', { name: 'Yritä uudelleen' })).toBeVisible({
    timeout: 15000,
  })
  await page.getByRole('link', { name: 'Tänään' }).click()
  await expect(page).toHaveURL(/\/school\/today/)
})

test('Fresh recognition leaves Finish available and reopening a summary never announces XP again', async ({
  page,
}) => {
  test.setTimeout(60000)
  await setupSchoolReport(page, 'learner', 'modern', 'dark')
  await page.setViewportSize({ width: 390, height: 844 })
  const balance = {
    mode: 'strict',
    remaining_seconds: 600,
    allowance_seconds: 900,
    used_seconds: 300,
    can_continue: false,
    stopped: false,
    extension_seconds: 0,
  }
  const view = {
    session_id: 'school-session-reward',
    assignment_id: 'assignment',
    scope_version: 1,
    objective_id: 'parts',
    objective: sampleAwards.awards[0].goal,
    total: 1,
    completed: 0,
    status: 'active',
    save_reasoning: true,
    save_progress: true,
    exercise: {
      exercise_id: 'task1',
      page_id: 'page42',
      printed_page: 42,
      question: 'Kumpi on suurempi?',
      english: null,
      options: ['⅓', '¼'],
      reason_required: false,
      puzzle: false,
      simpler: false,
      translated: false,
      help_available: false,
      generation_available: false,
    },
    draft: {
      exercise_id: 'task1',
      revision: 0,
      response: { answer: '', reasoning: '', strokes: [] },
    },
    balance,
    results: [],
    last_result: null,
    help_turn: null,
  }
  let finished = false
  let submissions = 0
  const getSession = () =>
    finished
      ? {
          ...view,
          completed: 1,
          status: balance.stopped ? 'limit' : 'completed',
          exercise: null,
          draft: null,
        }
      : view
  await page.route('**/api/school/**', route => {
    const path = new URL(route.request().url()).pathname
    const reply = (json: unknown) => route.fulfill({ json })
    if (path.endsWith('/me/today'))
      return reply({
        assignments: [{ assignment_id: view.assignment_id, scope_version: 1, balance }],
      })
    if (path.endsWith('/sessions/' + view.session_id)) return reply(getSession())
    if (path.endsWith('/time') || path.endsWith('/heartbeat')) return reply(balance)
    if (path.endsWith('/draft')) {
      const data = route.request().postDataJSON()
      view.draft = { ...data, revision: data.revision + 1 }
      return reply(view.draft)
    }
    if (path.endsWith('/attempts')) {
      submissions++
      return reply({
        exercise_id: 'task1',
        attempt_id: 'result-one',
        revision: route.request().postDataJSON().revision + 1,
        correct: true,
        reasoning: null,
        assisted: false,
        translated: false,
        feedback: 'Tunnistit suuremman osan.',
        events: ['improvement'],
        correction_of: null,
      })
    }
    if (path.endsWith('/complete')) {
      finished = true
      return reply(getSession())
    }
    if (path.endsWith('/me/achievements'))
      return reply({ ...sampleAwards, awards: [sampleAwards.awards[1]] })
    return route.fallback()
  })
  await page.goto('/school/learn/' + view.session_id, { waitUntil: 'domcontentloaded' })
  const choice = page.getByRole('radio', { name: 'yksi kolmasosa' })
  await expect(choice).toBeVisible({ timeout: 30000 })
  await choice.check()
  await page.getByRole('button', { name: 'Tarkista', exact: true }).click()
  const fresh = page.getByText('+10 XP', { exact: true })
  await expect(fresh).toBeVisible()
  await expect(page.getByText(/ilman matematiikan vihjettä/)).toBeVisible()
  const finish = page.getByRole('button', { name: 'Lopeta', exact: true })
  await finish.click()
  for (const reopen of [false, true]) {
    if (reopen) {
      Object.assign(balance, { stopped: true, remaining_seconds: 0, used_seconds: 900 })
      await page.reload()
      await expect(
        page.getByRole('heading', { name: 'Päivän harjoitusaika on täynnä.' })
      ).toBeVisible()
      await expect(page.getByRole('button', { name: /Jatka/ })).toHaveCount(0)
    }
    await expect(page.getByRole('heading', { name: 'Ratkaisin itse' })).toBeVisible()
    await expect(page.getByText('10 XP', { exact: true })).toBeVisible()
    await expect(fresh).toHaveCount(0)
  }
  await finish.click()
  await expect(page).toHaveURL(/\/school\/today/)
  expect(submissions).toBe(1)
})
