import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { beforeEach, expect, it, vi } from 'vitest'

import { initI18n } from '@/i18n/init'
import { schoolGet } from '@/features/school-learning/api'
import { DueReviews } from '@/features/school-learning/mastery/DueReviews'
import { Practice } from '@/features/school-learning/mastery/Practice'
import { en, fi } from '@/features/school-learning/mastery/messages'

vi.mock('@/features/school-learning/api', () => ({ schoolGet: vi.fn() }))
vi.mock('@/features/school-learning/lessons/StartLesson', () => ({
  StartLesson: ({
    assignmentId,
    objectiveId,
    kind,
    subtle,
  }: {
    assignmentId: string
    objectiveId: string
    kind: string
    subtle?: boolean
  }) => (
    <button data-secondary={Boolean(subtle)}>{[assignmentId, objectiveId, kind].join('-')}</button>
  ),
}))

const latest = {
  correct: false,
  support: 'independent',
  kind: 'unfamiliar',
  translated: true,
  reasoning: false,
  assessed_at: '2026-11-01T10:12:00Z',
  repeated: false,
}
const check = { count: 0, hits: 0, delay_seconds: null, state: 'untested', due_at: null }
const mastery = {
  level: 3,
  latest,
  results: [latest],
  early: check,
  delayed: check,
  day_seven_hits: null,
  teach_back: false,
  teach_back_attempted: false,
  attempted: 7,
  correct: 6,
  assisted: 1,
  independent_successes: 5,
  recalls: 2,
  transfers: 0,
  transfer_attempts: 1,
  reasoned_transfers: 0,
  reasoned_successes: 1,
  corrections: 1,
  unresolved: 0,
  familiar_count: 4,
  familiar_hits: 3,
  practice_kind: 'unfamiliar',
  due: [],
}
const goal = {
  objective_id: 'parts',
  goal: 'Vertaa murtolukuja',
  target: 4,
  needs_practice: true,
  mastery,
}
const assignment = {
  assignment_id: 'book1',
  title: 'Murtolukuja',
  deadline: '2026-11-18',
  assessed: 1,
  untested: ['Jaa'],
  completed: 6,
  total: 6,
  last_activity: latest.assessed_at,
  blocked: false,
  target_met: false,
  objectives: [
    goal,
    {
      ...goal,
      objective_id: 'other',
      goal: 'Jaa',
      mastery: { ...mastery, level: 0, latest: null, attempted: 0, results: [] },
    },
  ],
}

beforeEach(() => {
  const i18n = initI18n()
  i18n.addResourceBundle('en', 'school-mastery', en)
  i18n.addResourceBundle('fi', 'school-mastery', fi)
})

it('shows completion, recall and evidence apart from the target and practice after a later error', async () => {
  vi.mocked(schoolGet).mockResolvedValue({ recording: true, assignments: [assignment] })
  render(<Practice />)
  await screen.findByText(goal.goal)
  expect(screen.getByText(fi.level3)).toBeVisible()
  expect(within(screen.getAllByRole('article')[1]).getByText(fi.untested)).toBeVisible()
  expect(screen.getByText(fi.recentDifficulty)).toBeVisible()
  expect(screen.getByRole('button', { name: 'book1-parts-practice' })).toBeVisible()
  expect(screen.getAllByText(/1\s*\/\s*2/).length).toBeGreaterThan(0)
  fireEvent.click(screen.getAllByText(fi.evidence)[0])
  expect(screen.getByText(fi.translated)).toBeVisible()
  expect(screen.getByText(fi.reasoningMissing)).toBeVisible()
})

it('keeps an unclear submission visible without calling its objective assessed', async () => {
  const unclear = { ...latest, correct: null, reasoning: null }
  const untested = {
    ...goal,
    mastery: { ...mastery, level: 0, latest: unclear, attempted: 0, results: [unclear] },
  }
  vi.mocked(schoolGet).mockResolvedValue({
    recording: true,
    assignments: [{ ...assignment, assessed: 0, objectives: [untested], untested: [goal.goal] }],
  })
  render(<Practice />)
  const item = within((await screen.findAllByRole('article'))[0])
  expect(item.getByText(fi.demonstrated).nextElementSibling).toHaveTextContent(fi.untested)
  expect(item.queryByText(fi.insufficient)).toBeNull()
  expect(item.getByText(fi.latest).nextElementSibling).toHaveTextContent(fi.unclear)
})

it('separates loading failure from a caught-up review queue and retries', async () => {
  vi.mocked(schoolGet)
    .mockRejectedValueOnce(new Error('offline'))
    .mockResolvedValueOnce({ recording: true, reviews: [] })
  render(<DueReviews />)
  await screen.findByText(fi.unavailable)
  expect(screen.queryByText(fi.caughtUp)).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: fi.retry }))
  expect(await screen.findByText(fi.caughtUp)).toBeVisible()
})

it('offers only permitted practice in the current scope and explains a hard stop', async () => {
  vi.mocked(schoolGet).mockResolvedValue({
    recording: true,
    reviews: [
      { assignment_id: 'book1', objective_id: 'a', goal: 'Vertaa', kind: 'early', blocked: false },
      { assignment_id: 'book2', objective_id: 'b', goal: 'Jaa', kind: 'delayed', blocked: true },
    ],
  })
  render(<DueReviews />)
  expect(await screen.findByRole('button', { name: 'book1-a-early' })).toBeVisible()
  expect(screen.queryByRole('button', { name: 'book2-b-delayed' })).toBeNull()
  expect(screen.getByText(fi.blocked)).toBeVisible()
})

it('withholds old results when a resumed page is no longer authorised', async () => {
  vi.mocked(schoolGet)
    .mockResolvedValueOnce({ recording: true, assignments: [assignment] })
    .mockRejectedValueOnce(new Error('revoked'))
  render(<Practice />)
  await screen.findByText(goal.goal)
  fireEvent(window, new Event('pagehide'))
  expect(screen.queryByText(goal.goal)).toBeNull()
  fireEvent(window, new Event('pageshow'))
  await waitFor(() => expect(screen.getByText(fi.unavailable)).toBeVisible())
  expect(screen.queryByText(goal.goal)).toBeNull()
})

it.each([[], ['early'], ['teach_back', 'delayed']].map(due => ({ due })))(
  'keeps practice reachable after meeting the target, with reviews $due',
  async ({ due }) => {
    const reached = {
      ...goal,
      target: 3,
      needs_practice: false,
      mastery: {
        ...mastery,
        due,
        latest: { ...latest, correct: true, support: 'assisted' },
      },
    }
    vi.mocked(schoolGet).mockResolvedValue({
      recording: true,
      assignments: [{ ...assignment, target_met: true, objectives: [reached] }],
    })
    render(<Practice />)
    await screen.findByText(fi.goalMet)
    expect(screen.getByRole('button', { name: 'book1-parts-practice' })).toBeVisible()
    expect(
      screen.getAllByRole('button').filter(button => button.dataset.secondary === 'false')
    ).toEqual([screen.getByRole('button', { name: 'book1-parts-' + (due[0] ?? 'practice') })])
    for (const kind of due) {
      expect(screen.getByRole('button', { name: 'book1-parts-' + kind })).toBeVisible()
    }
  }
)

it.each([true, false])(
  'hides practice when time is over or progress disabled (recording %s)',
  async recording => {
    vi.mocked(schoolGet).mockResolvedValue({
      recording,
      assignments: [{ ...assignment, blocked: recording }],
    })
    render(<Practice />)
    await screen.findByText(recording ? fi.blocked : fi.recordingOff)
    expect(screen.queryByRole('button', { name: /book1-/ })).toBeNull()
  }
)
