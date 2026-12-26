import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { beforeEach, expect, it, vi } from 'vitest'

import { initI18n } from '@/i18n/init'
import { schoolGet } from '@/features/school-learning/api'
import { Achievements, AwardSummary } from '@/features/school-learning/rewards/Achievements'
import { Recognition } from '@/features/school-learning/rewards/Recognition'
import { en, fi } from '@/features/school-learning/rewards/messages'
import { sampleAwards } from './fixtures/school-achievements'

vi.mock('@/features/school-learning/api', () => ({ schoolGet: vi.fn() }))

const goal = sampleAwards.awards[0].goal
const fetch = vi.mocked(schoolGet)

beforeEach(() => {
  fetch.mockReset()
  const i18n = initI18n('en')
  i18n.addResourceBundle('en', 'school-rewards', en)
  i18n.addResourceBundle('fi', 'school-rewards', fi)
})

it('announces one improvement as text after confirmation without blocking Finish', () => {
  const finish = vi.fn()
  const renderFeedback = (events: readonly string[]) => (
    <>
      <Recognition events={events} objective={goal} />
      <button onClick={finish}>Lopeta</button>
    </>
  )
  const view = render(renderFeedback([]))
  expect(screen.queryByRole('status')).toBeNull()
  view.rerender(renderFeedback(['improvement', 'improvement', 'unverified']))
  expect(screen.getByRole('status')).toHaveTextContent('ilman matematiikan vihjettä')
  expect(screen.getAllByText('+10 XP')).toHaveLength(1)
  expect(screen.queryByText(/unverified/)).toBeNull()
  expect(screen.queryByRole('dialog')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Lopeta' }))
  expect(finish).toHaveBeenCalledOnce()
  view.rerender(renderFeedback([]))
  expect(screen.queryByText('+10 XP')).toBeNull()
})

it('names the explained correction, actual delay and objective without XP or forced motion', () => {
  render(
    <Recognition objective={goal} events={['correction', 'recall:9', 'recall:fake', 'recall:0']} />
  )
  const update = screen.getByRole('status')
  expect(update).toHaveTextContent('Perustelin korjaukseni')
  expect(update).toHaveTextContent(goal)
  expect(update).toHaveTextContent(fi.correctionReason)
  expect(update).toHaveTextContent('Kertaus onnistui 9 päivän kuluttua.')
  expect(update).not.toHaveTextContent(/XP|fake|0 päivän/)
  expect(update.querySelectorAll('button,a,[class*=animate]')).toHaveLength(0)
})

it('shows existing awards and their reason independently of mastery and without replaying celebrations', async () => {
  fetch.mockResolvedValue(sampleAwards)
  render(<Achievements />)
  const badge = await screen.findByRole('heading', { name: 'Perustelin korjaukseni' })
  const card = within(badge.closest('article')!)
  expect(card.getByText(goal)).toBeVisible()
  expect(card.getByText(fi.correctionReason)).toBeVisible()
  expect(card.queryByText(/XP/)).toBeNull()
  expect(screen.getByText(fi.improvement)).toBeVisible()
  expect(screen.getByText(fi.improvementReason)).toBeVisible()
  expect(screen.queryByText('+10 XP')).toBeNull()
  expect(fetch).toHaveBeenCalledWith('/me/achievements', expect.any(AbortSignal))
  expect(screen.getByRole('link', { name: fi.today })).toHaveAttribute('href', '/school/today')
})

it('discards the previous learner and any pending reply on a shared device', async () => {
  let complete!: (data: unknown) => void
  fetch
    .mockResolvedValueOnce(sampleAwards)
    .mockReturnValueOnce(
      new Promise(resolve => {
        complete = resolve
      })
    )
    .mockResolvedValueOnce({ recording: true, total_xp: 0, awards: [] })
  const view = render(<Achievements key="emma" />)
  await screen.findByText(fi.correction)
  fireEvent(window, new Event('focus'))
  fireEvent(window, new StorageEvent('storage', { key: 'deeptutor.authBoundary' }))
  expect(screen.queryByText(fi.correction)).toBeNull()
  view.rerender(<Achievements key="lee" />)
  await act(async () => complete(sampleAwards))
  expect(await screen.findByText(fi.empty)).toBeVisible()
  expect(screen.queryByText(fi.correction)).toBeNull()
  expect(screen.queryByText(goal)).toBeNull()
})

it('preserves ordinary learning when awards cannot load and offers an isolated retry', async () => {
  fetch
    .mockRejectedValueOnce(new Error('offline'))
    .mockResolvedValueOnce({ recording: false, total_xp: 0, awards: [] })
  render(<Achievements />)
  await screen.findByText(fi.unavailable)
  expect(screen.getByRole('link', { name: fi.today })).toBeVisible()
  fireEvent.click(screen.getByRole('button', { name: fi.retry }))
  expect(await screen.findByText(fi.off)).toBeVisible()
  expect(screen.queryByText(fi.empty)).toBeNull()
})

it('keeps Today reachable and the summary usable if recognition data is incomplete', async () => {
  fetch.mockResolvedValueOnce({ recording: true, total_xp: 0 }).mockResolvedValueOnce({
    ...sampleAwards,
    awards: [{ ...sampleAwards.awards[0], earned_at: 'invalid' }],
  })
  render(
    <>
      <AwardSummary objectiveId="parts" />
      <Achievements />
    </>
  )
  expect(await screen.findByText(fi.unavailable)).toBeVisible()
  expect(screen.getByRole('link', { name: fi.today })).toBeVisible()
  expect(screen.queryByText(fi.correction)).toBeNull()
  expect(screen.queryByText(fi.improvement)).toBeNull()
})

it('the summary uses only saved awards on this objective and never shows a new +10 prompt', async () => {
  fetch.mockResolvedValue(sampleAwards)
  const view = render(<AwardSummary objectiveId="other" />)
  await waitFor(() => expect(fetch).toHaveBeenCalledOnce())
  expect(screen.queryByText(fi.correction)).toBeNull()
  view.rerender(<AwardSummary objectiveId="parts" />)
  expect(await screen.findByText(fi.correction)).toBeVisible()
  expect(screen.getByText(fi.improvement)).toBeVisible()
  expect(screen.queryByText('+10 XP')).toBeNull()
  expect(screen.queryByRole('status')).toBeNull()
  expect(Object.keys(en).sort()).toEqual(Object.keys(fi).sort())
  expect(Object.values(fi).join(' ')).not.toMatch(/putki|kiire|menetät|kilpaile/i)
})
