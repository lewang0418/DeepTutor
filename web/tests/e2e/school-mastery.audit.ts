import { expect, test } from '@playwright/test'
import { sampleAssignment } from '../fixtures/school-report'
import { checkReportLayout, setupSchoolReport } from './fixtures/school-results'

for (const layout of ['classic', 'modern']) {
  for (const theme of ['light', 'dark']) {
    test(`School evidence in ${layout} ${theme}`, async ({ page }) => {
      test.setTimeout(90000)
      await setupSchoolReport(page, 'learner', layout, theme)
      await page.goto('/school/practice', { waitUntil: 'domcontentloaded' })
      await expect(page.getByRole('heading', { name: 'Edistymiseni' })).toBeVisible({
        timeout: 30000,
      })
      await expect(page.locator('html')).toHaveAttribute('data-ui-layout', layout)
      expect(await page.locator('html').evaluate(node => node.classList.contains('dark'))).toBe(
        theme === 'dark'
      )
      await expect(page.locator('.school-page time[datetime="2026-11-18"]')).toHaveText(
        '18.11.2026'
      )
      await expect(page.getByText('Kokeile vielä itse')).toBeVisible()
      await expect(page.getByText('4 · Osaan uudessa tilanteessa')).toBeVisible()
      const details = page.getByText('Miten tämä arvioitiin?')
      await details.focus()
      await page.keyboard.press('Enter')
      await expect(page.getByText('Englanninkielinen käännös käytössä')).toBeVisible()
      await page.screenshot({ path: test.info().outputPath('progress.png') })
      await checkReportLayout(page)
      await expect(details).toBeFocused()
      await page.keyboard.press('Enter')
      await expect(page.getByText('Englanninkielinen käännös käytössä')).toBeHidden()
    })
  }
}

test('A parent can match only previous teaching without adding notes', async ({ page }) => {
  test.setTimeout(90000)
  await setupSchoolReport(page, 'parent', 'modern', 'dark')
  let teaching: string | null = null
  const attempt_id = 'test_observed_opaque_id_1'
  await page.route('**/api/school/students/emma/evaluation**', route => {
    if (route.request().method() === 'PUT') {
      expect(route.request().postDataJSON()).toEqual({ attempt_id, teaching: 'no' })
      teaching = 'no'
    }
    return route.fulfill({
      json: {
        assignments: [
          {
            assignment_id: 'textbook',
            book: 'Matematiikka 4',
            deadline: '2026-11-18',
            objectives: ['Murtoluvut'],
            pending: false,
          },
        ],
        responses: [
          {
            assignment_id: 'textbook',
            session_id: 'observed',
            attempt_id,
            label: 'Vertaa lukuja.',
            teaching,
          },
        ],
      },
    })
  })
  await page.goto('/school/parent/evaluation?student=emma', { waitUntil: 'domcontentloaded' })
  await expect(page.getByText(attempt_id)).toBeVisible({ timeout: 30000 })
  await expect(page.locator('.school-page').getByRole('textbox')).toHaveCount(0)
  await checkReportLayout(page)
  const decision = page.getByRole('button', { name: 'No', exact: true })
  await decision.focus()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('status').filter({ hasText: /^No$/ })).toBeVisible()
  expect(teaching).toBe('no')
})

test('After reaching the target, ordinary practice can resume a fresh problem during a review', async ({
  page,
}) => {
  test.setTimeout(60000)
  await setupSchoolReport(page, 'learner', 'modern', 'light')
  await page.setViewportSize({ width: 390, height: 844 })
  const goal = sampleAssignment.objectives[0]
  const scope = {
    ...sampleAssignment,
    target_met: true,
    objectives: [
      {
        ...goal,
        target: 1,
        needs_practice: false,
        mastery: { ...goal.mastery, level: 1, due: ['early'] },
      },
    ],
  }
  const assignment_id = scope.assignment_id
  const session_id = 'school-session-resume'
  const balance = {
    mode: 'strict',
    remaining_seconds: 600,
    allowance_seconds: 900,
    used_seconds: 300,
    can_continue: false,
    stopped: false,
    extension_seconds: 0,
  }
  const question = 'Kumpi osa on suurempi?'
  const starts: unknown[] = []
  await page.route('**/api/school/**', route => {
    const path = new URL(route.request().url()).pathname
    const reply = (json: unknown) => route.fulfill({ json })
    if (path.endsWith('/me/today'))
      return reply({ assignments: [{ assignment_id, scope_version: 1, balance }] })
    if (path.endsWith('/me/progress')) return reply({ recording: true, assignments: [scope] })
    if (
      path.endsWith('/assignments/' + assignment_id + '/sessions') &&
      route.request().method() === 'POST'
    ) {
      starts.push(route.request().postDataJSON())
      return reply({ session_id })
    }
    if (path.endsWith('/sessions/' + session_id))
      return reply({
        session_id,
        assignment_id,
        scope_version: 1,
        objective_id: goal.objective_id,
        objective: goal.goal,
        total: 2,
        completed: 1,
        status: 'active',
        save_reasoning: true,
        save_progress: true,
        exercise: {
          exercise_id: 'fresh',
          page_id: 'page42',
          printed_page: 42,
          question,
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
          exercise_id: 'fresh',
          revision: 0,
          response: { answer: '', reasoning: '', strokes: [] },
        },
        balance,
        results: [],
        last_result: null,
        help_turn: null,
      })
    if (path.endsWith('/time') || path.endsWith('/heartbeat')) return reply(balance)
    return route.fallback()
  })
  await page.goto('/school/practice', { waitUntil: 'domcontentloaded' })
  await expect(page.getByRole('button', { name: 'Muistiharjoitus' })).toBeVisible({
    timeout: 30000,
  })
  const practice = page.getByRole('button', { name: 'Harjoittele', exact: true })
  await expect(practice).toBeVisible()
  await checkReportLayout(page)
  await practice.focus()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('heading', { name: question })).toBeVisible({ timeout: 15000 })
  expect(starts).toEqual([{ objective_id: goal.objective_id, kind: 'practice' }])
})
