import { expect, test, type Page } from '@playwright/test'
import { sourceModuleInventory } from './fixtures/modules'

const png = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=',
  'base64'
)

async function parent(page: Page, layout: string, theme: string) {
  const uploads: string[] = []
  const book = {
    book_id: 'b',
    student_id: 'emma',
    title: 'Matematiikka 4',
    edition: '',
    grade: 4,
    subject: 'mathematics',
    verified_count: 0,
    page_count: 0,
  }
  let created = false
  let revision = 1
  let verified = false
  let content = {
    printed: 42,
    chapter: 'Murtoluvut',
    exercises: '1',
    visuals: 'Kuva',
    regions: [
      {
        box: [0, 0, 1000, 1000],
        text: 'Kumpi on suurempi, 1/3 vai 1/4?',
        section: 'Vertailu',
        concepts: [],
      },
    ],
    issues: [],
  }
  await page.addInitScript(
    ({ layout, theme }) => {
      localStorage.setItem('deeptutor.ui-layout', layout)
      localStorage.setItem('deeptutor-theme', theme)
    },
    { layout, theme }
  )
  await page.route('**/api/**', route => {
    const request = route.request()
    const { pathname: path, searchParams } = new URL(request.url())
    const json = (data: unknown) => route.fulfill({ json: data })
    if (path === '/api/modules') return json(sourceModuleInventory)
    if (path === '/api/auth/status')
      return json({
        enabled: true,
        authenticated: true,
        user_id: 'parent',
        username: 'alex',
        role: 'user',
        preset: 'standard',
      })
    if (path === '/api/settings/ui') return json({ language: 'en', theme, ui_layout: layout })
    if (path === '/api/school/me/access')
      return json({ user_id: 'parent', portal: 'parent', revision: 'r1' })
    if (path === '/api/school/students')
      return json([
        { student_id: 'emma', name: 'Emma', permissions: ['assign_materials'] },
        { student_id: 'leo', name: 'Leo', permissions: ['assign_materials'] },
      ])
    if (path === '/api/school/textbooks') {
      expect(request.headers()['x-school-principal']).toBe('parent')
      if (request.method() === 'POST') {
        expect(request.postDataJSON()).toMatchObject({
          title: 'Matematiikka 4',
          student_id: 'emma',
          grade: 4,
          subject: 'mathematics',
        })
        created = true
        return json(book)
      }
      return json(created && searchParams.get('student_id') === 'emma' ? [book] : [])
    }
    if (path === '/api/school/textbooks/b/imports') {
      expect(request.headers()['x-school-principal']).toBe('parent')
      const file =
        request
          .postDataBuffer()
          ?.toString('latin1')
          .match(/filename="(.*?)"/)?.[1] ?? ''
      uploads.push(file)
      book.page_count++
      return json({ import_id: 'im', item_id: 'item', status: 'queued', attempts: 0, error: null })
    }
    if (path === '/api/school/textbooks/b/pages') {
      const pages = uploads.map((_, index) => ({
        page_id: 'p' + index,
        book_id: 'b',
        revision,
        file_type: 'image',
        verified,
        locator: 1,
        conflicts: [],
        content: { ...content, printed: 42 + index },
      }))
      return json({ book, imports: [], pages, expected: [], missing: [] })
    }
    if (path.startsWith('/api/school/pages/') && path.endsWith('/source'))
      return route.fulfill({ body: png, contentType: 'image/png' })
    if (path === '/api/school/pages/p0') {
      content = request.postDataJSON().content
      revision++
      return json({})
    }
    if (path === '/api/school/pages/p0/verify') {
      expect(request.postDataJSON().revision).toEqual(2)
      verified = true
      revision++
      book.verified_count++
      return json({})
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
  return uploads
}

for (const layout of ['classic', 'modern']) {
  for (const theme of ['light', 'dark']) {
    test(
      'Parent reviews a book with keyboard and touch targets in ' + layout + ' ' + theme,
      async ({ page }) => {
        test.setTimeout(90000)
        const uploads = await parent(page, layout, theme)
        const button = (name: string) => page.getByRole('button', { name, exact: true })
        const panel = page.locator('.school-page')
        const noOverflow = async () =>
          expect(await panel.evaluate(node => node.scrollWidth <= node.clientWidth + 1)).toBe(true)
        await page.setViewportSize({ width: 390, height: 844 })
        await page.goto('/school/parent/textbooks?student=emma', { waitUntil: 'domcontentloaded' })
        await expect(page.getByText('Create a book to add page photos or a PDF.')).toBeVisible({
          timeout: 30000,
        })
        await expect(page.locator('html')).toHaveAttribute('data-ui-layout', layout)
        expect(await page.locator('html').evaluate(node => node.classList.contains('dark'))).toBe(
          theme === 'dark'
        )
        expect((await button('New textbook').boundingBox())!.height).toBeGreaterThanOrEqual(44)
        await noOverflow()
        await button('New textbook').press('Enter')
        await page.getByLabel('Book title').fill('Matematiikka 4')
        await button('Create book').click()
        await expect(page.getByLabel('Subject')).toBeFocused()
        await page.getByLabel('Subject').selectOption('mathematics')
        await button('Create book').click()
        await button('Add pages').click()
        const photo = (name: string) => ({ name, mimeType: 'image/png', buffer: png })
        await page.getByLabel('Take a photo').setInputFiles(photo('unreadable.png'))
        await page.getByLabel('Retake page 1').setInputFiles(photo('second.png'))
        await page.getByLabel('Choose images or PDF').setInputFiles(photo('first.png'))
        await button('Move page 2 earlier').press('Enter')
        await noOverflow()
        await page.setViewportSize({ width: 844, height: 390 })
        await expect(page.getByText('1. first.png')).toBeVisible()
        expect(uploads).toEqual([])
        await button('Confirm and import').click()
        await page.getByText('Page 42', { exact: true }).click()
        expect(uploads).toEqual(['first.png', 'second.png'])
        await page.setViewportSize({ width: 390, height: 844 })
        await noOverflow()
        await page.evaluate(() => (document.documentElement.style.fontSize = '200%'))
        await noOverflow()
        await page.setViewportSize({ width: 820, height: 1100 })
        await noOverflow()
        await page.evaluate(() => (document.documentElement.style.fontSize = ''))
        await page.getByLabel('Compare unit fractions').check()
        await button('Save corrections').click()
        await page.getByLabel('I checked the text, skills and images against the original.').check()
        await button('Verify this page').click()
        await expect(panel.getByText('1 of 2 pages verified')).toBeVisible()
        await button('Back to pages').click()
        await page.setViewportSize({ width: 1440, height: 900 })
        await noOverflow()
        await panel.getByRole('link', { name: 'All textbooks' }).click()
        await expect(panel.getByText('1 of 2 pages verified')).toBeVisible()
        await panel.getByRole('combobox', { name: 'Learner', exact: true }).selectOption('leo')
        await expect(page.getByText('Create a book to add page photos or a PDF.')).toBeVisible()
        await expect(panel.getByText('Matematiikka 4')).toHaveCount(0)
      }
    )
  }
}
