import { expect, test, type Page } from '@playwright/test'
import { sampleReport } from '../fixtures/school-report'
import { checkReportLayout, setupSchoolReport } from './fixtures/school-results'
import { measureDashboard } from './fixtures/school-wa21'

async function family(page: Page, layout = 'modern', theme = 'light') {
  await setupSchoolReport(page, 'parent', layout, theme)
  await page.setViewportSize({ width: 1440, height: 900 })
  const profiles = ['Emma', 'Lee'].map(name => ({
    name,
    student_id: name.toLowerCase(),
    permissions: ['view_reports'],
  }))
  await page.route(/\/api\/school\/students(?:\?.*)?$/, route => route.fulfill({ json: profiles }))
  const state = { emma: sampleReport('Emma', true), lee: sampleReport('Lee'), emmaCode: 200 }
  await page.route('**/api/school/students/emma/insights**', route =>
    route.fulfill({ status: state.emmaCode, json: state.emmaCode === 200 ? state.emma : {} })
  )
  await page.route('**/api/school/students/lee/insights**', route =>
    route.fulfill({ json: state.lee })
  )
  return state
}

for (const [layout, theme] of [
  ['classic', 'light'],
  ['modern', 'dark'],
]) {
  test(`Family evidence and the suggested activity in ${layout} ${theme}`, async ({ page }) => {
    test.setTimeout(90000)
    const data = await family(page, layout, theme)
    await page.goto('/school/parent', { waitUntil: 'domcontentloaded' })
    const emma = page.getByRole('article', { name: 'Emma' })
    const lee = page.getByRole('article', { name: 'Lee' })
    await expect(emma.getByText('Compare two equal paper strips')).toBeVisible({ timeout: 30000 })
    await expect(lee.getByText('Lee · Matematiikka 4')).toBeVisible()
    await expect(lee.getByText('Compare two equal paper strips')).toHaveCount(0)
    await page.screenshot({ path: test.info().outputPath('overview.png') })
    const detail = lee.getByText('See the evidence')
    await detail.focus()
    await page.keyboard.press('Enter')
    await expect(lee.getByText('More independent work needed')).toBeVisible()
    await expect(lee.getByRole('link', { name: 'Open original page 42' })).toHaveAttribute(
      'href',
      '/school/parent/textbooks?student=lee&book=math&page=folio&revision=3'
    )
    await checkReportLayout(page)
    await emma.getByRole('link', { name: 'See the activity' }).click()
    await expect(page.getByText(/Fold two equal strips of paper/)).toBeVisible()
    const steps = page.getByText('Practise together')
    await steps.focus()
    await page.keyboard.press('Enter')
    await expect(page.getByText(/Line up the ends of the strips/)).toBeVisible()
    await checkReportLayout(page)
    data.emma = sampleReport('Emma')
    await page.evaluate(() => window.dispatchEvent(new Event('focus')))
    await expect(page.getByText(/No recurring difficulty/)).toBeVisible()
    await expect(page.getByText(/Fold two equal strips of paper/)).toHaveCount(0)
  })
}

test('Two child reports refresh, retry and revoke independently', async ({ page }) => {
  test.setTimeout(50000)
  const data = await family(page)
  data.emmaCode = 503
  await page.goto('/school/parent')
  const emma = page.getByRole('article', { name: 'Emma' })
  const lee = page.getByRole('article', { name: 'Lee' })
  await expect(emma.getByRole('alert')).toBeVisible()
  await expect(lee.getByText('Lee · Matematiikka 4')).toBeVisible()
  await lee.getByText('See the evidence').click()
  data.emmaCode = 200
  await emma.getByRole('button', { name: 'Try again' }).click()
  await expect(emma.getByText('Emma · Matematiikka 4')).toBeVisible()
  await expect(lee.getByText('More independent work needed')).toBeVisible()
  data.emma = sampleReport('Emma', true, 3)
  data.lee = sampleReport('Lee', false, 4)
  await expect(emma.getByText('3 / 6', { exact: true })).toBeVisible({ timeout: 12000 })
  await expect(lee.getByText('4 / 6', { exact: true })).toBeVisible({ timeout: 12000 })
  data.emmaCode = 403
  await page.evaluate(() => window.dispatchEvent(new Event('focus')))
  await expect(emma).toHaveCount(0)
  await expect(lee.getByText('4 / 6', { exact: true })).toBeVisible()
})

test('WA21 measurement waits for confirmed visible results and rejects a failed card', async ({
  page,
}) => {
  test.setTimeout(90000)
  const data = await family(page)
  // Browser fixtures verify the measuring instrument only. No timing here establishes NFR07.
  expect(await measureDashboard(page, ['Emma', 'Lee'], 30000)).toBeGreaterThan(0)
  data.emmaCode = 503
  await expect(measureDashboard(page, ['Emma', 'Lee'])).rejects.toThrow('WA21 failed')
})
