import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'

import { initI18n } from '@/i18n/init'
import { AUTH_BOUNDARY_KEY } from '@/lib/auth'
import { SchoolAccess } from '@/features/school-learning/SchoolAccess'
import { SchoolWorkspace } from '@/features/school-learning/SchoolWorkspace'
import { ExerciseWorkspace } from '@/features/school-learning/lessons/ExerciseWorkspace'
import { fi } from '@/features/school-learning/lessons/messages'

const inventory = vi.hoisted(() => [{ id: 'school-learning', installed: true, enabled: true }])
vi.mock('@/hooks/useModules', () => ({ useModules: () => ({ modules: inventory, error: false }) }))
vi.mock('next/navigation', () => ({
  usePathname: () => '/school/learn/work',
  useRouter: () => ({ replace: vi.fn(), push: vi.fn() }),
}))
vi.mock('@/features/school-learning/assignments/useLearningTime', () => ({
  useLearningTime: () => ({ balance: null, error: false, resume: vi.fn(), refresh: vi.fn() }),
}))

const draftText = 'Sama kokonainen, eri osat'
const active = {
  session_id: 'work',
  assignment_id: 'book',
  scope_version: 1,
  objective_id: 'parts',
  objective: 'Murtoluvut',
  completed: 0,
  total: 6,
  status: 'active',
  save_progress: true,
  save_reasoning: true,
  exercise: {
    exercise_id: 'first',
    page_id: 'page',
    printed_page: 42,
    question: 'Kumpi on suurempi?',
    options: ['⅓', '¼'],
    reason_required: true,
    translated: false,
    puzzle: false,
    simpler: false,
  },
  draft: {
    exercise_id: 'first',
    revision: 4,
    response: { answer: '', reasoning: '', strokes: [] },
  },
  balance: { stopped: false, remaining_seconds: 180 },
  results: [],
  last_result: null,
  help_turn: null,
}

beforeEach(() => {
  vi.useFakeTimers()
  initI18n('en')
})

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

async function advance(ms = 0) {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(ms)
  })
}

async function disconnect() {
  const connection = {
    offline: false,
    denied: false,
    actor: 'emma',
    version: 1,
    todayUnavailable: false,
  }
  const writes: { actor: string | null; body: typeof active.draft }[] = []
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, options: RequestInit) => {
      const path = new URL(url, 'http://localhost').pathname
      if (connection.offline) throw new TypeError('Network unavailable')
      if (path === '/api/auth/status')
        return Response.json({
          authenticated: true,
          enabled: true,
          role: 'user',
          preset: 'learner',
          user_id: connection.actor,
        })
      if (path === '/api/school/me/today') {
        if (connection.todayUnavailable) return Response.json({}, { status: 503 })
        if (connection.denied)
          return Response.json({ detail: { retryable: false } }, { status: 403 })
        return Response.json({
          assignments:
            connection.actor === 'emma'
              ? [
                  {
                    assignment_id: 'book',
                    scope_version: connection.version,
                  },
                ]
              : [],
        })
      }
      if (path === '/api/school/sessions/work') return Response.json(active)
      if (path === '/api/school/sessions/work/draft') {
        const body = JSON.parse(String(options.body))
        writes.push({ actor: new Headers(options.headers).get('X-School-Principal'), body })
        return Response.json({ ...body, revision: body.revision + 1 })
      }
      throw new Error('Unexpected request')
    })
  )
  render(
    <SchoolAccess>
      <SchoolWorkspace>
        <ExerciseWorkspace sessionId="work" />
      </SchoolWorkspace>
    </SchoolAccess>
  )
  await advance()
  const input = screen.getByRole('textbox', { name: fi.explain })
  connection.offline = true
  fireEvent.change(input, { target: { value: draftText } })
  await advance(500)
  expect(screen.getByText(fi.unsaved)).toBeVisible()
  await advance(31_000)
  return { connection, writes, input }
}

it('keeps unsent text through a failed learner gate refresh and waits for reauthorisation', async () => {
  const { connection, input, writes } = await disconnect()
  expect(input).toBeVisible()
  expect(input).toHaveValue(draftText)
  expect(screen.getByText(fi.reconnecting)).toBeVisible()
  connection.offline = false
  connection.todayUnavailable = true
  fireEvent(window, new Event('online'))
  await advance()
  expect(writes).toEqual([])
  expect(input).toBeVisible()
  connection.todayUnavailable = false
  await advance(5_000)
  expect(writes).toEqual([
    {
      actor: 'emma',
      body: { ...active.draft, response: { ...active.draft.response, reasoning: draftText } },
    },
  ])
  expect(input).toHaveValue(draftText)
  expect(screen.getByText(fi.saved)).toBeVisible()
  expect(screen.queryByText(fi.reconnecting)).toBeNull()
})

it.each(['denial', 'changed scope', 'sibling', 'sibling during outage'])(
  'discards the pending answer on %s without writing it',
  async change => {
    const { connection, writes } = await disconnect()
    connection.offline = false
    connection.denied = change === 'denial'
    connection.version = change === 'changed scope' ? 2 : 1
    connection.actor = change.startsWith('sibling') ? 'lee' : 'emma'
    connection.todayUnavailable = change === 'sibling during outage'
    fireEvent(window, new Event('online'))
    await advance()
    expect(screen.queryByDisplayValue(draftText)).toBeNull()
    expect(writes).toEqual([])
  }
)

it('conceals work after a visibility change and clears it on a shared-device account event', async () => {
  const { input } = await disconnect()
  const hidden = vi.spyOn(document, 'hidden', 'get').mockReturnValue(true)
  fireEvent(document, new Event('visibilitychange'))
  expect(input).not.toBeVisible()
  hidden.mockReturnValue(false)
  fireEvent(document, new Event('visibilitychange'))
  await advance()
  expect(input).toBeInTheDocument()
  expect(input).not.toBeVisible()
  fireEvent(window, new Event(AUTH_BOUNDARY_KEY))
  await advance()
  expect(screen.queryByDisplayValue(draftText)).toBeNull()
})
