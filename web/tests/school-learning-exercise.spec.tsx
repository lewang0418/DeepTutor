import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, expect, it, vi } from 'vitest'

import { initI18n } from '@/i18n/init'
import { ApiError } from '@/shared/api/errors'
import { ExerciseWorkspace } from '@/features/school-learning/lessons/ExerciseWorkspace'
import { StartLessons } from '@/features/school-learning/lessons/StartLesson'
import { en, fi } from '@/features/school-learning/lessons/messages'
import type { components } from '@/contracts/generated/api'

const mock = vi.hoisted(() => ({ get: vi.fn(), send: vi.fn(), push: vi.fn(), resume: vi.fn() }))
vi.mock('@/features/school-learning/api', () => ({ schoolGet: mock.get, schoolSend: mock.send }))
vi.mock('next/navigation', () => ({ useRouter: () => ({ push: mock.push, replace: mock.push }) }))
vi.mock('@/features/school-learning/assignments/useLearningTime', () => ({
  useLearningTime: () => ({ balance: null, error: false, resume: mock.resume, refresh: vi.fn() }),
}))
vi.mock('@/features/school-learning/assignments/SourceViewer', () => ({
  SourceViewer: ({ onClose, pageId }: { onClose: () => void; pageId: string }) => (
    <button onClick={onClose}>Sulje {pageId}</button>
  ),
}))

const language = initI18n('en')
language.addResourceBundle('fi', 'school-lessons', fi)
language.addResourceBundle('en', 'school-lessons', en)

type View = components['schemas']['LessonView']
const question = 'Kumpi on suurempi, ⅓ vai ¼? Perustele.'
const translation = 'Which is larger, ⅓ or ¼? Explain your reasoning.'
const initial: View = {
  session_id: 'session1',
  assignment_id: 'assignment',
  scope_version: 1,
  objective_id: 'parts',
  objective: 'Osaan verrata murtolukuja.',
  completed: 2,
  total: 6,
  status: 'active',
  exercise: {
    exercise_id: 'task3',
    page_id: 'page42',
    printed_page: 42,
    question,
    english: translation,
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
  balance: {
    mode: 'strict',
    remaining_seconds: 600,
    allowance_seconds: 900,
    used_seconds: 300,
    can_continue: false,
    stopped: false,
    extension_seconds: 0,
  },
  results: [],
  last_result: null,
  save_reasoning: true,
  save_progress: true,
  help_turn: null,
}
const outcome: components['schemas']['LessonOutcome'] = {
  exercise_id: 'task3',
  attempt_id: 'initial',
  correct: true,
  reasoning: true,
  assisted: false,
  translated: false,
  feedback: 'Osat on jaettu tasan.',
  revision: 6,
  events: [],
  correction_of: null,
}
const denied = new ApiError({
  scope: 'session',
  code: 'ACCESS_DENIED',
  status: 403,
  retryable: false,
  message: 'Access denied',
})

beforeEach(() => {
  mock.get.mockReset().mockResolvedValue(initial)
  mock.send.mockReset().mockImplementation((path, _method, data) => {
    if (path.endsWith('/draft')) return Promise.resolve({ ...data, revision: data.revision + 1 })
    if (path.endsWith('/translation'))
      return Promise.resolve({ ...initial.exercise, translated: true })
    if (path.endsWith('/attempts')) return Promise.resolve(outcome)
    return Promise.resolve(initial)
  })
})

it('shows a single start or resume control for each authorised objective', async () => {
  const user = userEvent.setup()
  mock.get.mockResolvedValueOnce([
    {
      objective_id: 'parts',
      objective: 'Tavoite',
      status: 'ongoing',
      completed: 2,
      total: 6,
      session_id: 'session1',
      scope_version: 1,
      can_continue: false,
    },
  ])
  render(<StartLessons assignmentId="assignment" />)
  await user.click(await screen.findByRole('button', { name: /Jatka/ }))
  await waitFor(() =>
    expect(mock.push).toHaveBeenCalledWith('/school/learn/session1?dt_workspace=')
  )
  expect(mock.send).toHaveBeenCalledWith('/assignments/assignment/sessions', 'POST', {
    kind: 'normal',
    objective_id: 'parts',
  })
})

it('keeps Finnish, choices, reasoning and focus when toggling English or the source', async () => {
  const user = userEvent.setup()
  render(<ExerciseWorkspace sessionId="session1" />)
  await screen.findByText(question)
  expect(screen.getByText('Sivu 42')).toBeVisible()
  expect(screen.getByText('3 / 6')).toBeVisible()
  await user.click(screen.getByRole('radio', { name: /kolmasosa/i }))
  const reason = screen.getByRole('textbox', { name: /perustele/i })
  await user.type(reason, 'Sama kokonainen')
  await user.click(screen.getByRole('button', { name: 'English' }))
  expect(await screen.findByText(translation)).toHaveAttribute('lang', 'en')
  expect(screen.getByText(question)).toBeVisible()
  const source = screen.getByRole('button', { name: /Näytä kirja/ })
  await user.click(source)
  await user.click(await screen.findByRole('button', { name: 'Sulje page42' }))
  expect(reason).toHaveValue('Sama kokonainen')
  expect(screen.getByRole('radio', { name: /kolmasosa/i })).toBeChecked()
  await waitFor(() => expect(source).toHaveFocus())
  await screen.findByText('Tallennettu')
  expect(mock.send.mock.calls.at(-1)?.[2].response).toMatchObject({
    answer: '⅓',
    reasoning: 'Sama kokonainen',
  })
})

it('leaves unsent changes visible, announces only confirmed saves and protects newer versions', async () => {
  const user = userEvent.setup()
  mock.send.mockRejectedValueOnce(new Error('offline'))
  render(<ExerciseWorkspace sessionId="session1" />)
  const input = await screen.findByRole('textbox', { name: /Perustele/i })
  await user.type(input, 'Tässä')
  await screen.findByText(/ei ole vielä tallennettu/i)
  expect(input).toHaveValue('Tässä')
  expect(screen.queryByText('Tallennettu')).not.toBeInTheDocument()
  fireEvent(window, new Event('online'))
  await screen.findByText('Tallennettu')
  mock.send.mockRejectedValueOnce(
    new ApiError({
      scope: 'session',
      code: 'DRAFT_CONFLICT',
      status: 409,
      retryable: false,
      message: 'Conflict',
    })
  )
  await user.type(input, ' on uutta')
  expect(await screen.findByText(/toisella laitteella/i)).toBeVisible()
  expect(input).toHaveValue('Tässä on uutta')
  expect(screen.getByRole('button', { name: 'Tarkista' })).toBeDisabled()
})

it('offers a safe retry under the original submission ID without calling a technical error wrong', async () => {
  const user = userEvent.setup()
  mock.get.mockResolvedValue({
    ...initial,
    draft: { ...initial.draft, response: { answer: '⅓', reasoning: 'Sama määrä' } },
  })
  mock.send.mockRejectedValueOnce(new Error('connection lost'))
  render(<ExerciseWorkspace sessionId="session1" />)
  await user.click(await screen.findByRole('button', { name: 'Tarkista' }))
  expect(await screen.findByText(/tarkistusta ei/i)).toBeVisible()
  await user.click(screen.getByRole('button', { name: 'Yritä uudelleen' }))
  expect(await screen.findByText(outcome.feedback)).toBeVisible()
  expect(mock.send.mock.calls[0][2]).toEqual(mock.send.mock.calls[1][2])
  expect(mock.send.mock.calls[1][2].submission_id).toBeTruthy()
})

it('uses an equivalent keyboard model, permits undo and keeps the model in the saved work', async () => {
  const user = userEvent.setup()
  render(<ExerciseWorkspace sessionId="session1" />)
  await user.click(await screen.findByRole('button', { name: /Piirrä/ }))
  await user.click(await screen.findByRole('button', { name: /Lisää suikaleet/ }))
  const parts = screen.getByRole('combobox', { name: /Ylempi.*osien määrä/i })
  await user.selectOptions(parts, '3')
  expect(parts).toHaveValue('3')
  await user.click(screen.getByRole('button', { name: 'Kumoa' }))
  expect(parts).toHaveValue('2')
  await user.click(screen.getByRole('button', { name: 'Tee uudelleen' }))
  expect(parts).toHaveValue('3')
  await screen.findByText('Tallennettu')
  expect(mock.send.mock.calls.at(-1)?.[2].response.model.left_parts).toBe(3)
})

it('removes protected state on a revoked history restore', async () => {
  render(<ExerciseWorkspace sessionId="session1" />)
  await screen.findByText(question)
  mock.get.mockRejectedValue(denied)
  act(() => window.dispatchEvent(new Event('pageshow')))
  await waitFor(() => expect(screen.queryByText(question)).not.toBeInTheDocument())
  expect(await screen.findByRole('link', { name: /Tänään/ })).toHaveAttribute(
    'href',
    '/school/today'
  )
})

it('clears a scheduled review that is no longer eligible on focus', async () => {
  render(<ExerciseWorkspace sessionId="session1" />)
  await screen.findByText(question)
  mock.get.mockRejectedValue(
    new ApiError({
      scope: 'session',
      code: 'REVIEW_UNAVAILABLE',
      status: 409,
      retryable: false,
      message: 'Review unavailable',
    })
  )
  act(() => window.dispatchEvent(new Event('focus')))
  expect(await screen.findByText(fi.unavailable)).toBeVisible()
  expect(screen.queryByText(question)).not.toBeInTheDocument()
  expect(screen.getByRole('link', { name: fi.today })).toHaveAttribute('href', '/school/today')
})

it('only offers Finish at a strict limit and tells completed from remaining', async () => {
  mock.get.mockResolvedValue({
    ...initial,
    balance: { ...initial.balance, stopped: true, remaining_seconds: 0 },
    status: 'limit',
    exercise: null,
    draft: null,
    total: 3,
  })
  render(<ExerciseWorkspace sessionId="session1" />)
  expect(await screen.findByText(/2 tehtävää valmiina/)).toBeVisible()
  expect(screen.getByText(/1 tehtävä jäljellä/)).toBeVisible()
  expect(screen.queryByText(question)).toBeNull()
  expect(screen.getByRole('button', { name: 'Lopeta' })).toBeEnabled()
  expect(screen.queryByRole('button', { name: /Jatka/ })).toBeNull()
})

it('retains the partial stroke on stylus cancellation and rejects stale pointer moves', async () => {
  const user = userEvent.setup()
  render(<ExerciseWorkspace sessionId="session1" />)
  await user.click(await screen.findByRole('button', { name: /Piirrä/ }))
  const area = await screen.findByRole('img', { name: /Piirtoalue/ })
  const pointer = { pointerType: 'pen', pointerId: 6, clientX: 0.25, clientY: 0.5, button: 0 }
  fireEvent.pointerDown(area, pointer)
  fireEvent.pointerMove(area, { ...pointer, clientX: 0.4 })
  fireEvent.pointerCancel(area, pointer)
  fireEvent.pointerMove(area, { ...pointer, pointerId: 7, clientX: 0.8 })
  await screen.findByText('Tallennettu')
  const strokes = mock.send.mock.calls.at(-1)?.[2].response.strokes
  expect(strokes).toHaveLength(1)
  expect(strokes[0]).toHaveLength(2)
})

it('links a correction to the original and opens fresh practice without carrying help', async () => {
  const user = userEvent.setup()
  const wrong = {
    ...outcome,
    correct: false,
    reasoning: null,
    feedback: 'Miten päätit vastauksesi?',
  }
  const corrected = {
    ...outcome,
    attempt_id: 'corrected',
    correction_of: wrong.attempt_id,
    revision: 8,
    total: 7,
    next_step: 'fresh',
    feedback: 'Korjasit vastauksesi.',
  }
  mock.get.mockResolvedValue({
    ...initial,
    completed: 3,
    last_result: wrong,
    results: [wrong],
    draft: { ...initial.draft, response: { answer: '¼', reasoning: '' }, revision: 6 },
  })
  mock.send.mockImplementation(async (path, _method, data) => {
    if (path.endsWith('/draft')) return { ...data, revision: data.revision + 1 }
    if (path.endsWith('/attempts')) return corrected
    if (path.endsWith('/advance'))
      return {
        ...initial,
        completed: 3,
        total: 7,
        exercise: {
          ...initial.exercise,
          exercise_id: 'fresh',
          question: 'Kumpi on suurempi, ½ vai ⅕? Perustele.',
        },
        draft: { ...initial.draft, exercise_id: 'fresh', revision: 0 },
        results: [wrong, corrected],
      }
    return initial
  })
  render(<ExerciseWorkspace sessionId="session1" />)
  expect(await screen.findByText('Miten päätit vastauksesi?')).toBeVisible()
  expect(screen.queryByText(fi.answerOK)).not.toBeInTheDocument()
  await user.click(screen.getByRole('button', { name: 'Korjaa vastausta' }))
  expect(screen.getByRole('radio', { name: /neljäsosa/i })).toBeChecked()
  await user.click(screen.getByRole('radio', { name: /kolmasosa/i }))
  const reason = screen.getByRole('textbox', { name: 'Perustele' })
  await user.type(reason, 'Sama kokonainen, eri määrä osia.')
  await user.click(screen.getByRole('button', { name: 'Tarkista' }))
  expect(await screen.findByText(corrected.feedback)).toBeVisible()
  expect(screen.getByText('3 / 7')).toBeVisible()
  expect(screen.getByText('Korjaus')).toBeVisible()
  expect(mock.send.mock.calls.find(([p]) => p.endsWith('/attempts'))?.[2]).toMatchObject({
    correction_of: 'initial',
    response: { answer: '⅓', reasoning: 'Sama kokonainen, eri määrä osia.' },
  })
  await user.click(screen.getByRole('button', { name: 'Seuraava tehtävä' }))
  await screen.findByText('Kumpi on suurempi, ½ vai ⅕? Perustele.')
  expect(screen.getByText('4 / 7')).toBeVisible()
  expect(screen.getByRole('button', { name: 'Vihje' })).toHaveAttribute('aria-expanded', 'false')
  expect(screen.getByRole('textbox', { name: 'Perustele' })).toHaveValue('')
  expect(screen.getByRole('button', { name: 'English' })).toBeEnabled()
})

it('preserves the first identity on resumed unsupported corrections and offers simpler practice', async () => {
  const user = userEvent.setup()
  const wrong = { ...outcome, correct: false, reasoning: false, feedback: 'Vertasit nimittäjiä.' }
  const unclear = {
    ...outcome,
    attempt_id: 'unclear',
    correction_of: wrong.attempt_id,
    correct: null,
    reasoning: null,
    feedback: 'Voitko kertoa lisää?',
    revision: 8,
  }
  mock.get.mockResolvedValue({
    ...initial,
    completed: 3,
    last_result: unclear,
    results: [wrong, unclear],
    draft: { ...initial.draft, revision: 8, response: { answer: '⅓', reasoning: 'Ehkä' } },
  })
  mock.send.mockResolvedValueOnce({
    ...outcome,
    correction_of: wrong.attempt_id,
    attempt_id: 'revision',
    next_step: 'simpler',
    total: 7,
    revision: 9,
  })
  render(<ExerciseWorkspace sessionId="session1" />)
  expect(await screen.findByText('Voitko kertoa lisää?')).toBeVisible()
  expect(screen.getByText('3 / 6')).toBeVisible()
  expect(screen.queryByText(fi.answerOK)).not.toBeInTheDocument()
  await user.click(screen.getByRole('button', { name: 'Perustele' }))
  await user.click(screen.getByRole('button', { name: 'Tarkista' }))
  await screen.findByText(outcome.feedback)
  expect(mock.send.mock.calls[0][2].correction_of).toBe('initial')
  expect(screen.getByText(/kokeillaan suikaleilla/i)).toBeVisible()
})

it('offers a safe stop if no verified variant exists and keeps the accepted answer', async () => {
  const user = userEvent.setup()
  mock.get.mockResolvedValue({ ...initial, completed: 3, last_result: outcome, results: [outcome] })
  mock.send.mockRejectedValueOnce(
    new ApiError({
      scope: 'session',
      code: 'PRACTICE_VARIANT_UNAVAILABLE',
      status: 409,
      retryable: false,
      message: 'Unavailable',
    })
  )
  render(<ExerciseWorkspace sessionId="session1" />)
  await user.click(await screen.findByRole('button', { name: 'Seuraava tehtävä' }))
  expect(await screen.findByText(/uutta tarkistettua tehtävää/i)).toBeVisible()
  expect(screen.getByRole('link', { name: fi.practice })).toHaveAttribute(
    'href',
    '/school/practice'
  )
  expect(screen.getByText(outcome.feedback)).toBeVisible()
  expect(screen.getByRole('button', { name: 'Lopeta' })).toBeEnabled()
})

it('accepts a voluntary explanation on a simpler item before checking', async () => {
  const user = userEvent.setup()
  mock.get.mockResolvedValue({
    ...initial,
    exercise: { ...initial.exercise, reason_required: false, simpler: true },
  })
  render(<ExerciseWorkspace sessionId="session1" />)
  await user.click(await screen.findByRole('radio', { name: /neljäsosa/i }))
  await user.click(screen.getByRole('button', { name: 'Lisää perustelu' }))
  await user.type(screen.getByRole('textbox', { name: 'Perustele' }), 'Koska 4 on suurempi kuin 3.')
  await user.click(screen.getByRole('button', { name: 'Tarkista' }))
  await waitFor(() => expect(mock.send.mock.calls.at(-1)?.[0]).toContain('/attempts'))
  expect(mock.send.mock.calls.at(-1)?.[2].response).toMatchObject({
    answer: '¼',
    reasoning: 'Koska 4 on suurempi kuin 3.',
  })
})

it('closes historical work when a fresh policy withholds saved reasoning', async () => {
  const user = userEvent.setup()
  let reasoning = true
  mock.get.mockImplementation(async path => {
    if (path === '/me/achievements') return { recording: true, total_xp: 0, awards: [] }
    if (path.endsWith('/work'))
      return {
        outcome,
        question,
        printed_page: 42,
        answer: { answer: '1/11', reasoning: 'Yksityinen perustelu' },
      }
    return {
      ...initial,
      exercise: null,
      draft: null,
      status: 'summary',
      completed: 3,
      results: [outcome],
      save_reasoning: reasoning,
    }
  })
  render(<ExerciseWorkspace sessionId="session1" />)
  await user.click(await screen.findByText('Aiemmat vastaukset'))
  await user.click(await screen.findByRole('button', { name: 'Näytä vastaukseni' }))
  expect(await screen.findByText('Yksityinen perustelu')).toBeVisible()
  expect(screen.getByText(question)).toHaveAttribute('aria-hidden', 'true')
  expect(
    screen.getByText('Kumpi on suurempi, yksi kolmasosa vai yksi neljäsosa? Perustele.')
  ).toBeInTheDocument()
  expect(screen.getByText('1/11')).toHaveAttribute('aria-hidden', 'true')
  expect(screen.getByText('1 jaettuna luvulla 11')).toBeInTheDocument()
  reasoning = false
  fireEvent(window, new Event('focus'))
  await waitFor(() => expect(screen.queryByText('Yksityinen perustelu')).not.toBeInTheDocument())
})

it('restores a partially saved correction for the same attempt after reload', async () => {
  const user = userEvent.setup()
  const wrong = {
    ...outcome,
    correct: false,
    reasoning: null,
    feedback: 'Miten päätit vastauksesi?',
  }
  mock.get.mockResolvedValue({
    ...initial,
    exercise: { ...initial.exercise, first_attempt_id: wrong.attempt_id },
    last_result: wrong,
    results: [wrong],
    completed: 3,
    draft: { ...initial.draft, response: { answer: '⅓', reasoning: 'Korjaukseni' }, revision: 7 },
  })
  mock.send.mockResolvedValueOnce({
    ...outcome,
    attempt_id: 'corrected',
    correction_of: wrong.attempt_id,
    revision: 8,
  })
  render(<ExerciseWorkspace sessionId="session1" />)
  expect(await screen.findByRole('textbox', { name: 'Perustele' })).toHaveValue('Korjaukseni')
  await user.click(screen.getByRole('button', { name: 'Tarkista' }))
  await screen.findByText(outcome.feedback)
  expect(mock.send.mock.calls.at(-1)?.[2]).toMatchObject({
    revision: 7,
    correction_of: wrong.attempt_id,
  })
})
