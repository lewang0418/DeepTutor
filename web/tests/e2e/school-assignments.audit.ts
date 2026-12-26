import { expect, test, type Page } from '@playwright/test'
import { sourceModuleInventory } from './fixtures/modules'

const goal = {
  concept: 'unit_comparison',
  goal: 'Osaan verrata yksikkömurtolukuja ja perustella vastaukseni.',
}
const student = {
  student_id: 'emma',
  name: 'Emma',
  permissions: ['assign_materials', 'manage_learning_time'],
}
const book = {
  student_id: 'emma',
  book_id: 'b',
  title: 'Matematiikka 4',
  grade: 4,
  subject: 'mathematics',
  edition: 'Syksy',
  verified_count: 2,
  page_count: 2,
}
const pages = [42, 43].map((printed, index) => ({
  page_id: 'p' + printed,
  book_id: 'b',
  revision: 3,
  file_type: 'pdf',
  locator: 5 + index,
  verified: true,
  conflicts: [],
  content: {
    printed,
    chapter: 'Murtoluvut',
    exercises: '1',
    visuals: 'Kuva',
    issues: [],
    regions: [
      {
        box: [0, 0, 1000, 1000],
        section: 'Vertailu',
        text: 'Kumpi on suurempi, 1/3 vai 1/4?',
        concepts: ['unit_comparison'],
      },
    ],
  },
}))
const references = pages.map(p => ({
  page_id: p.page_id,
  revision: p.revision,
  printed: p.content.printed,
  sections: ['Vertailu'],
}))
const body = {
  assignment_id: 'a',
  student_id: 'emma',
  book_id: 'b',
  book_title: book.title,
  version: 1,
  scope_version: 0,
  plan: {
    selection: { whole: false, pages: [42, 43] },
    goals: [goal],
    target: 3,
    deadline: '2027-01-08',
    recall_days: 2,
    english: true,
    policy: { allowance_seconds: 900, mode: 'limited', extension_seconds: 300 },
  },
  status: 'draft',
  issues: [],
  references,
  overdue: false,
}
const summary = {
  assignment_id: 'a',
  book_title: book.title,
  subject: 'mathematics',
  scope_version: 1,
  objectives: [{ ...goal, objective_id: 'o', target: 3, recall_days: 2 }],
  references,
  deadline: '2027-01-08',
  overdue: false,
  english: true,
  balance: {
    ...body.plan.policy,
    remaining_seconds: 900,
    used_seconds: 0,
    stopped: false,
    can_continue: false,
  },
}

async function setup(page: Page, layout: string, theme: string) {
  const state = { child: false, revoked: false, saved: false, published: 0 }
  await page.addInitScript(
    ({ layout, theme }) => {
      localStorage.setItem('deeptutor.ui-layout', layout)
      localStorage.setItem('deeptutor-theme', theme)
    },
    { layout, theme }
  )
  await page.route('**/api/**', route => {
    const request = route.request()
    const { pathname: path } = new URL(request.url())
    const json = (data: unknown) => route.fulfill({ json: data })
    if (path === '/api/modules') return json(sourceModuleInventory)
    if (path === '/api/auth/status')
      return json(
        state.child
          ? {
              enabled: true,
              authenticated: true,
              user_id: 'emma',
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
            }
          : {
              enabled: true,
              authenticated: true,
              user_id: 'alex',
              username: 'alex',
              role: 'user',
              preset: 'standard',
            }
      )
    if (path === '/api/settings/ui') return json({ language: 'en', theme, ui_layout: layout })
    if (path === '/api/school/me/access')
      return json({ user_id: 'alex', portal: 'parent', revision: 'r1' })
    if (path === '/api/school/students')
      return json([student, { ...student, student_id: 'lee', name: 'Lee' }])
    if (path === '/api/school/students/lee/assignments')
      return json({ goals: [goal], assignments: [], daily_minutes: null, english: false })
    if (path === '/api/school/students/emma/assignments') {
      if (request.method() === 'POST') {
        const data = request.postDataJSON()
        expect(data.book_id).toBe('b')
        expect(data.plan).toMatchObject(body.plan)
        state.saved = true
        return json(body)
      }
      return json({ goals: [goal], assignments: [], daily_minutes: 15, english: true })
    }
    if (path === '/api/school/textbooks') return json([book])
    if (path === '/api/school/textbooks/b/pages')
      return json({ book, pages, imports: [], expected: [], missing: [] })
    if (path === '/api/school/assignments/a/preview') {
      expect(request.postDataJSON()).toEqual({ version: 1 })
      return json({ ...body, preview_id: 'key' })
    }
    if (path === '/api/school/assignments/a/publish') {
      expect(request.postDataJSON()).toEqual({ version: 1, preview_id: 'key' })
      state.published++
      return json({ ...body, version: 2, scope_version: 1, status: 'published' })
    }
    if (path === '/api/school/me/today')
      return json({ assignments: state.published && !state.revoked ? [summary] : [] })
    if (path === '/api/school/me/assignments/a') return json(summary)
    if (path === '/api/school/assignments/a/sessions')
      return json([
        {
          objective_id: 'o',
          objective: goal.goal,
          status: 'new',
          session_id: null,
          completed: 0,
          total: 6,
          scope_version: 1,
          can_continue: false,
        },
      ])
    if (path === '/api/school/assignments/a/time')
      return state.revoked ? route.fulfill({ status: 409, json: {} }) : json(summary.balance)
    if (path === '/api/school/assignments/a/pages/p42/source') {
      if (state.revoked) return route.fulfill({ status: 409, json: {} })
      if (route.request().headers().accept === 'text/plain') {
        expect(new URL(route.request().url()).searchParams.get('scope_version')).toBe('1')
        return route.fulfill({
          contentType: 'text/plain; charset=utf-8',
          headers: { 'X-School-Printed': '42' },
          body: 'Kumpi on suurempi, ⅓ vai 1/11?',
        })
      }
      return route.fulfill({
        contentType: 'image/png',
        headers: { 'X-School-Printed': '42' },
        body: Buffer.from(
          'iVBORw0KGgoAAAANSUhEUgAAAAwAAABICAIAAABN3oPKAAAAMklEQVR4nO3QsQ0AMAjEQPD+O38kFoA6smtX10lqi/VwkmCiDuGEBEiABEiABEjA1wQPDHQDjS1N4mgAAAAASUVORK5CYII=',
          'base64'
        ),
      })
    }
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
  return state
}

for (const layout of ['classic', 'modern']) {
  for (const theme of ['light', 'dark']) {
    test('Publish and inspect a scoped assignment in ' + layout + ' ' + theme, async ({ page }) => {
      test.setTimeout(90000)
      const state = await setup(page, layout, theme)
      const panel = page.locator('.school-page')
      const button = (name: string) => panel.getByRole('button', { name, exact: true })
      const noOverflow = async () =>
        expect(await panel.evaluate(node => node.scrollWidth <= node.clientWidth + 1)).toBe(true)
      await page.setViewportSize({ width: 390, height: 844 })
      await page.goto('/school/parent/assignments?student=emma', { waitUntil: 'domcontentloaded' })
      await expect(button('New assignment')).toBeVisible({ timeout: 40000 })
      await expect(page.locator('html')).toHaveAttribute('data-ui-layout', layout)
      expect(await page.locator('html').evaluate(node => node.classList.contains('dark'))).toBe(
        theme === 'dark'
      )
      expect((await button('New assignment').boundingBox())!.height).toBeGreaterThanOrEqual(44)
      const started = Date.now()
      await button('New assignment').press('Enter')
      await button('Choose…').click()
      const range = panel.getByLabel('Printed pages or ranges')
      await range.fill('42–44')
      await expect(panel.getByText('Missing page 44')).toBeVisible()
      await range.fill('42-43')
      await button('Sections').press('Enter')
      await expect(panel.getByText('2 distinct pages')).toBeVisible()
      await button('Pages').press('Enter')
      await expect(range).toHaveValue('42-43')
      await panel.getByLabel('Compare unit fractions').selectOption({ label: goal.goal })
      await panel.getByLabel('Due date').fill('2027-01-08')
      await expect(panel.getByLabel('Daily minutes for this assignment')).toHaveValue('15')
      await panel.getByRole('radio', { name: 'Limited extension' }).check()
      await panel.getByLabel('Extra minutes', { exact: true }).fill('5')
      await noOverflow()
      await page.evaluate(() => (document.documentElement.style.fontSize = '200%'))
      await noOverflow()
      await page.setViewportSize({ width: 820, height: 1100 })
      await noOverflow()
      await page.evaluate(() => (document.documentElement.style.fontSize = ''))
      await button('Review assignment').click()
      await expect(button('Publish assignment')).toBeVisible()
      expect(state.saved).toBeTruthy()
      expect(state.published).toBe(0)
      await expect(panel.getByText('8.1.2027')).toBeVisible()
      await button('Publish assignment').press('Enter')
      await expect(panel.getByText('Assignment published')).toBeVisible()
      expect(state.published).toBe(1)
      expect(Date.now() - started).toBeLessThan(120000)
      await panel.getByLabel('Subject').selectOption('mathematics')
      await panel.getByLabel('Status').selectOption('draft')
      await expect(panel.getByText('No assignments to show.')).toBeVisible()
      await panel.getByLabel('Status').selectOption('published')
      await button('Review assignment details').click()
      await expect(button('Review changes')).toBeVisible()
      await button('Back to assignments').click()
      await expect(panel.getByLabel('Status')).toHaveValue('published')
      await expect(panel.getByLabel('Subject')).toHaveValue('mathematics')
      await button('Review assignment details').click()
      await expect(button('Review changes')).toBeVisible()
      await panel.getByLabel('Learner').selectOption('lee')
      await expect(panel.getByLabel('Learner')).toHaveValue('lee')
      await expect(page).toHaveURL(/[?&]student=lee(&|$)/)
      expect(new URL(page.url()).searchParams.get('dt_workspace')).toBe('')
      await expect(panel.getByText('No assignments to show.')).toBeVisible()
      await expect(button('Review changes')).toHaveCount(0)
      await expect(panel.getByText(goal.goal)).toHaveCount(0)
      state.child = true
      await page.setViewportSize({ width: 390, height: 844 })
      await page.goto('/school/assignments', { waitUntil: 'domcontentloaded' })
      await expect(button('Avaa tehtävä')).toBeVisible({ timeout: 30000 })
      await expect(button('Aloita')).toBeVisible()
      await expect(panel.getByText(goal.goal)).toBeVisible()
      await button('Avaa tehtävä').click()
      await expect(panel.getByText('Tänään jäljellä 15 min')).toBeVisible()
      const first = panel.getByRole('button', { name: 'Sivu 42 · Vertailu' })
      await first.press('Enter')
      const back = button('Takaisin tehtävään')
      await expect(back).toBeFocused({ timeout: 20000 })
      await expect(panel.getByRole('img', { name: 'Oppikirjan sivu 42' })).toBeVisible()
      await noOverflow()
      await page.evaluate(() => (document.documentElement.style.fontSize = '200%'))
      const scroll = panel.getByRole('region', { name: 'Selaa sivua 42' })
      await back.press('Tab')
      await expect(button('Näytä teksti')).toBeFocused()
      await page.keyboard.press('Tab')
      await expect(scroll).toBeFocused()
      await page.keyboard.press('End')
      await expect.poll(() => scroll.evaluate(node => node.scrollTop)).toBeGreaterThan(0)
      await noOverflow()
      await page.keyboard.press('Shift+Tab')
      await page.keyboard.press('Enter')
      await expect(panel.getByText('Kumpi on suurempi, ⅓ vai 1/11?')).toBeVisible()
      expect(await scroll.ariaSnapshot()).toContain('yksi kolmasosa vai 1 jaettuna luvulla 11')
      await noOverflow()
      await page.keyboard.press('Escape')
      await page.evaluate(() => (document.documentElement.style.fontSize = '100%'))
      await expect(first).toBeFocused()
      await page.setViewportSize({ width: 1440, height: 900 })
      await first.click()
      await expect(back).toBeVisible()
      await expect(first).toBeVisible()
      await noOverflow()
      state.revoked = true
      await page.evaluate(() => window.dispatchEvent(new Event('focus')))
      await expect(panel.getByRole('img', { name: 'Oppikirjan sivu 42' })).toHaveCount(0)
    })
  }
}
