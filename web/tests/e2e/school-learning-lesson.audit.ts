import { expect, test, type Page } from '@playwright/test'
import { sourceModuleInventory } from './fixtures/modules'

const question = 'Kumpi on suurempi, ⅓ vai ¼? Perustele.'
const english = 'Which is larger, ⅓ or ¼? Explain your reasoning.'
const hint =
  'Ota kaksi yhtä pitkää paperisuikaletta. Jaa kumpikin yhtä suuriin osiin tehtävän lukujen mukaan. Vertaa yhtä palaa kummastakin.'
const feedback = 'Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät.'
const balance = {
  mode: 'strict',
  remaining_seconds: 600,
  allowance_seconds: 900,
  used_seconds: 300,
  can_continue: false,
  stopped: false,
  extension_seconds: 0,
}

async function setup(
  page: Page,
  layout: string,
  theme: string,
  interrupt = false,
  malformed = false
) {
  const commands: string[] = []
  const submitted: string[] = []
  let revoked = false
  const view = {
    session_id: 'school-session-one',
    assignment_id: 'assignment',
    scope_version: 1,
    objective_id: 'parts',
    objective: 'Osaan verrata murtolukuja.',
    completed: 2,
    total: 6,
    status: 'active',
    save_reasoning: true,
    save_progress: true,
    exercise: {
      exercise_id: 'task3',
      page_id: 'page42',
      printed_page: 42,
      question,
      english,
      options: ['⅓', '¼'],
      reason_required: true,
      puzzle: false,
      simpler: false,
      translated: false,
      help_available: false,
      generation_available: false,
    },
    draft: {
      exercise_id: 'task3',
      revision: 4,
      response: { answer: '', reasoning: '', strokes: [] },
    },
    balance,
    results: [],
    last_result: null,
    help_turn: null,
  }
  await page.addInitScript(
    ({ theme, layout }) => {
      localStorage.setItem('deeptutor-theme', theme)
      localStorage.setItem('deeptutor.ui-layout', layout)
    },
    { theme, layout }
  )
  await page.route('**/api/**', route => {
    const path = new URL(route.request().url()).pathname
    const json = (value: unknown) => route.fulfill({ json: value })
    if (path === '/api/modules') return json(sourceModuleInventory)
    if (path === '/api/auth/status')
      return json({
        enabled: true,
        authenticated: true,
        user_id: 'learner1',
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
    if (path === '/api/settings/ui') return json({ theme, ui_layout: layout, language: 'en' })
    if (path === '/api/school/me/today')
      return json({ assignments: [{ assignment_id: 'assignment', scope_version: 1, balance }] })
    if (path === '/api/school/sessions/school-session-one') {
      if (revoked)
        return route.fulfill({ status: 403, json: { detail: { error_code: 'ACCESS_DENIED' } } })
      return json(view)
    }
    if (path.endsWith('/heartbeat') || path.endsWith('/time')) return json(balance)
    if (path === '/api/school/assignments/assignment/pages/page42/source') {
      expect(new URL(route.request().url()).searchParams.get('scope_version')).toBe('1')
      return route.fulfill({
        headers: { 'X-School-Printed': '42', 'Content-Type': 'image/png' },
        body: Buffer.from(
          'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=',
          'base64'
        ),
      })
    }
    if (path.endsWith('/draft')) {
      const data = route.request().postDataJSON()
      view.draft = { ...data, revision: data.revision + 1 }
      return json(view.draft)
    }
    if (path.endsWith('/translation')) {
      view.exercise.translated = true
      return json(view.exercise)
    }
    if (path.endsWith('/attempts')) {
      const data = route.request().postDataJSON()
      submitted.push(data.submission_id)
      return json({
        exercise_id: 'task3',
        attempt_id: 'initial',
        correct: true,
        reasoning: true,
        assisted: true,
        translated: true,
        feedback,
        revision: data.revision + 1,
        events: [],
        correction_of: null,
      })
    }
    if (path.endsWith('/complete'))
      return json({ ...view, status: 'summary', completed: 3, exercise: null, draft: null })
    if (path === '/api/dashboard/learning-index')
      return json({ sources: { mastery: [], books: [], practice: [], watching: [] }, failed: [] })
    if (path === '/api/workspaces') return json({ workspaces: [], active_workspace_id: '' })
    if (path === '/api/sessions') return json({ sessions: [] })
    if (path === '/api/system/status') return json({ backend: { status: 'online' } })
    return route.fulfill({ status: 404, json: {} })
  })
  await page.routeWebSocket(/\/ws(?:\?|$)/, socket => {
    socket.onMessage(raw => {
      const command = JSON.parse(String(raw))
      if (command.type === 'start_turn' && command.config?.school_exercise === 'task3') {
        expect(command.content).toBe('')
        commands.push('start')
      } else if (command.type === 'resume_from' && command.turn_id === 'school-turn-help') {
        commands.push('resume-' + command.seq)
      } else return
      expect(command.protocol_version).toBe('2.0')
      const action = command.config?.action
      const method =
        action === 'diagram'
          ? 'Suikaleet ovat yhtä pitkät.'
          : action === 'steps'
            ? 'Laske osat.'
            : action === 'example'
              ? 'Leikkaa kaksi yhtä pitkää nauhaa.'
              : hint
      for (const [index, type] of ['stage_start', 'content', 'result', 'done'].entries()) {
        if (interrupt && command.type === 'start_turn' && index === 2) {
          void socket.close({ code: 1012 })
          return
        }
        if (index < (command.seq ?? 0)) continue
        socket.send(
          JSON.stringify({
            protocol_version: '2.0',
            type,
            turn_id: 'school-turn-help',
            source: 'deep_question',
            stage: 'generation',
            content: type === 'content' ? method : '',
            metadata:
              type === 'done'
                ? { status: 'completed' }
                : type === 'content'
                  ? {
                      english: 'Compare one piece from each.',
                      diagram: action === 'diagram' ? (malformed ? [0, 222] : [3, 4]) : undefined,
                    }
                  : {},
            session_id: view.session_id,
            seq: index + 1,
            timestamp: 1234,
          })
        )
      }
    })
  })
  return {
    view,
    submitted,
    commands,
    revoke: () => {
      revoked = true
    },
  }
}

test.use({ hasTouch: true })

for (const [layout, theme] of [
  ['classic', 'light'],
  ['modern', 'dark'],
]) {
  test(
    'Fraction lesson supports touch, rotation and keyboard in ' + layout + ' ' + theme,
    async ({ page }, info) => {
      test.setTimeout(90000)
      await page.emulateMedia({ reducedMotion: 'reduce' })
      const fixture = await setup(page, layout, theme)
      await page.setViewportSize({ width: 1024, height: 1290 })
      await page.goto('/school/learn/school-session-one', { waitUntil: 'domcontentloaded' })
      await expect(page.getByText(question)).toBeVisible({ timeout: 30000 })
      const article = page.locator('article').filter({ hasText: question })
      await expect(article.getByText('Sivu 42')).toBeVisible()
      await expect(article.getByText('3 / 6', { exact: true })).toBeVisible()
      await expect(article.getByText('Tehtävä 3 / 6', { exact: true })).toBeAttached()
      expect(await page.locator('html').evaluate(node => node.classList.contains('dark'))).toBe(
        theme === 'dark'
      )
      for (const button of await article.getByRole('button').all()) {
        const box = await button.boundingBox()
        expect(box?.width).toBeGreaterThanOrEqual(44)
        expect(box?.height).toBeGreaterThanOrEqual(44)
      }
      const radio = article.getByRole('radio', { name: /kolmasosa/i })
      await radio.tap()
      const input = article.getByRole('textbox', { name: 'Perustele' })
      await input.fill(feedback)
      await article.getByRole('button', { name: 'English' }).tap()
      await expect(article.getByText(english)).toHaveAttribute('lang', 'en')
      await expect(article.getByText(question)).toBeVisible()
      await expect(article.getByText('Tallennettu')).toBeVisible()
      const showBook = article.getByRole('button', { name: 'Näytä kirja' })
      await showBook.tap()
      await expect(page.getByRole('img', { name: 'Oppikirjan sivu 42' })).toBeVisible()
      await expect(page.getByRole('button', { name: 'Takaisin tehtävään' })).toBeFocused()
      await page.keyboard.press('Escape')
      await expect(showBook).toBeFocused()
      await expect(input).toHaveValue(feedback)
      await expect(radio).toBeChecked()
      await page.screenshot({ path: info.outputPath('exercise.png') })
      await page.setViewportSize({ width: 1280, height: 800 })
      await expect(input).toHaveValue(feedback)
      await expect(radio).toBeChecked()
      await page.evaluate(() => {
        document.documentElement.style.zoom = '2'
      })
      expect(
        await article.evaluate(element => element.scrollWidth - element.clientWidth)
      ).toBeLessThanOrEqual(1)
      await expect(input).toHaveValue(feedback)
      await page.evaluate(() => {
        document.documentElement.style.zoom = '1'
      })
      await article.getByRole('button', { name: /Piirrä/ }).tap()
      const canvas = article.getByRole('img', { name: /Piirtoalue/ })
      await canvas.tap({ position: { x: 60, y: 40 } })
      await expect(canvas.locator('circle')).toHaveCount(1)
      await article.getByRole('button', { name: 'Kumoa' }).tap()
      await expect(canvas.locator('circle')).toHaveCount(0)
      await article.getByRole('button', { name: 'Tee uudelleen' }).tap()
      await expect(article.getByText('Tallennettu')).toBeVisible()
      expect(fixture.view.draft.response.strokes.length).toBe(1)
      await page.reload({ waitUntil: 'domcontentloaded' })
      await expect(input).toHaveValue(feedback)
      await expect(canvas.locator('circle')).toHaveCount(1)
      await page.setViewportSize({ width: 640, height: 400 })
      const hintButton = article.getByRole('button', { name: 'Vihje' })
      await hintButton.focus()
      await page.keyboard.press('Enter')
      await expect(article.getByText(hint)).toBeVisible()
      const help = article.getByRole('complementary', { name: 'Vihje' })
      await expect(help.getByText('Compare one piece from each.')).toHaveAttribute('lang', 'en')
      await help.getByRole('button', { name: 'Näytä kuva' }).tap()
      await expect(
        help.getByRole('img', { name: /Ylempi suikale.*3 yhtä suurta osaa, 0 väritetty/ })
      ).toBeVisible()
      await expect(
        help.getByRole('img', { name: /Alempi suikale.*4 yhtä suurta osaa, 0 väritetty/ })
      ).toBeVisible()
      expect(await help.innerText()).not.toContain('⅓')
      expect(await help.innerText()).not.toContain('¼')
      await help.screenshot({ path: info.outputPath('diagram.png') })
      await help.getByRole('button', { name: 'Pienin askelin' }).tap()
      await expect(help.getByText('Laske osat.')).toBeVisible()
      await help.getByRole('button', { name: 'Arjen esimerkki' }).tap()
      await expect(help.getByText('Leikkaa kaksi yhtä pitkää nauhaa.')).toBeVisible()
      const passage = help.getByRole('button', { name: 'Katso kirjan kohtaa' })
      await passage.tap()
      await expect(page.getByRole('img', { name: 'Oppikirjan sivu 42' })).toBeVisible()
      await page.keyboard.press('Escape')
      await expect(passage).toBeFocused()
      await page.keyboard.press('Escape')
      await expect(hintButton).toBeFocused()
      await expect(input).toHaveValue(feedback)
      await expect(radio).toBeChecked()
      expect(
        await article.evaluate(element => element.scrollWidth - element.clientWidth)
      ).toBeLessThanOrEqual(1)
      expect(
        await page.evaluate(
          text => JSON.stringify([localStorage, sessionStorage]).includes(text),
          feedback
        )
      ).toBe(false)
      const check = article.getByRole('button', { name: 'Tarkista' })
      await check.focus()
      await expect(check).toBeFocused()
      await page.keyboard.press('Enter')
      await expect(article.getByText(feedback, { exact: true })).toBeVisible()
      expect(fixture.submitted).toHaveLength(1)
      await article.getByRole('button', { name: 'Lopeta' }).tap()
      await expect(page.getByText('3 tehtävää valmiina')).toBeVisible()
      fixture.revoke()
      await page.evaluate(() => window.dispatchEvent(new Event('pageshow')))
      await expect(page.getByText(/Tätä tehtävää ei voi nyt avata/)).toBeVisible()
      await expect(page.getByText(question)).toHaveCount(0)
    }
  )
}

test('Replays only the missing help suffix after a socket interruption', async ({ page }) => {
  test.setTimeout(60000)
  const fixture = await setup(page, 'modern', 'light', true)
  await page.goto('/school/learn/school-session-one', { waitUntil: 'domcontentloaded' })
  const hintButton = page.getByRole('button', { name: 'Vihje' })
  await expect(hintButton).toBeVisible({ timeout: 30000 })
  await hintButton.click()
  await expect(page.getByText(hint)).toHaveCount(1)
  await expect.poll(() => fixture.commands, { timeout: 10000 }).toEqual(['start', 'resume-2'])
  await expect(page.getByText(hint)).toHaveCount(1)
  await expect(page.getByRole('button', { name: 'Tarkista' })).toBeEnabled()
})

test('Withholds malformed partitions and keeps an available alternative and the draft', async ({
  page,
}) => {
  test.setTimeout(60000)
  const fixture = await setup(page, 'modern', 'light', false, true)
  await page.goto('/school/learn/school-session-one', { waitUntil: 'domcontentloaded' })
  const input = page.getByRole('textbox', { name: 'Perustele' })
  await expect(input).toBeVisible({ timeout: 30000 })
  await input.fill('Oma keskeneräinen vastaus')
  await page.getByRole('button', { name: 'Vihje' }).tap()
  const help = page.getByRole('complementary', { name: 'Vihje' })
  await help.getByRole('button', { name: 'Näytä kuva' }).tap()
  await expect(help.getByRole('alert')).toBeVisible()
  await expect(help.getByRole('img')).toHaveCount(0)
  await expect(help.getByText('Suikaleet ovat yhtä pitkät.')).toHaveCount(0)
  await help.getByRole('button', { name: 'Pienin askelin' }).tap()
  await expect(help.getByText('Laske osat.')).toBeVisible()
  await expect(input).toHaveValue('Oma keskeneräinen vastaus')
  expect(fixture.commands).toEqual(['start', 'start', 'start'])
})

test('An offline focus change keeps an unsaved answer until the connection returns', async ({
  page,
}) => {
  test.setTimeout(60000)
  const fixture = await setup(page, 'modern', 'light')
  await page.goto('/school/learn/school-session-one', { waitUntil: 'domcontentloaded' })
  const input = page.getByRole('textbox', { name: 'Perustele' })
  await expect(input).toBeVisible({ timeout: 30000 })
  const note = 'Oma perustelu katkon aikana'
  const revision = fixture.view.draft.revision
  let down = true
  let offlineRefreshes = 0
  await page.route('**/api/**', route => {
    const path = new URL(route.request().url()).pathname
    if (down && path === '/api/modules') offlineRefreshes++
    return down ? route.abort('internetdisconnected') : route.fallback()
  })
  await page.context().setOffline(true)
  await input.fill(note)
  await expect(page.getByText('Työtä ei ole vielä tallennettu.', { exact: false })).toBeVisible()
  await page.evaluate(async () => {
    window.dispatchEvent(new Event('focus'))
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))
  })
  await expect(input).toHaveValue(note)
  down = false
  const refreshed = page.waitForResponse(r => new URL(r.url()).pathname === '/api/modules')
  await page.context().setOffline(false)
  expect((await refreshed).ok()).toBe(true)
  await expect.poll(() => fixture.view.draft.response.reasoning).toBe(note)
  await expect(input).toHaveValue(note)
  expect(offlineRefreshes).toBe(0)
  expect(fixture.view.draft.revision).toBe(revision + 1)
})
