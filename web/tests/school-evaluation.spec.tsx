import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { beforeEach, expect, it, vi } from 'vitest'

import { initI18n } from '@/i18n/init'
import { schoolGet, schoolSend } from '@/features/school-learning/api'
import { Evaluation } from '@/features/school-learning/mastery/Evaluation'
import { en, fi } from '@/features/school-learning/mastery/messages'

vi.mock('@/features/school-learning/api', () => ({ schoolGet: vi.fn(), schoolSend: vi.fn() }))

const response = {
  attempt_id: 'a111',
  session_id: 's1',
  assignment_id: 'a',
  label: 'Vertaa lukuja.',
  teaching: null,
}
const assignment = {
  assignment_id: 'a',
  book: 'Koulu',
  deadline: '2026-11-18',
  objectives: ['Murtoluvut'],
  pending: false,
}
const sheet = { assignments: [assignment], responses: [response] }

beforeEach(() => {
  const i18n = initI18n()
  i18n.addResourceBundle('en', 'school-mastery', en)
  i18n.addResourceBundle('fi', 'school-mastery', fi)
  vi.mocked(schoolGet).mockResolvedValue(sheet)
})

it('matches only prior teaching and opaque reference, with visible saved status', async () => {
  vi.mocked(schoolSend).mockResolvedValue({
    ...sheet,
    responses: [{ ...response, teaching: 'yes' }],
  })
  render(<Evaluation studentId="child" />)
  expect(await screen.findByText('a111')).toBeVisible()
  expect(screen.getByText('Vertaa lukuja.')).toBeVisible()
  expect(screen.queryByRole('textbox')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: en.yes }))
  await waitFor(() =>
    expect(schoolSend).toHaveBeenCalledWith(
      '/students/child/evaluation',
      'PUT',
      { attempt_id: 'a111', teaching: 'yes' },
      expect.any(AbortSignal)
    )
  )
  expect(await screen.findByText(en.yes)).toBeVisible()
  expect(screen.queryByRole('button', { name: en.yes })).toBeNull()
})

it('marks only the next session and cancels that request', async () => {
  vi.mocked(schoolSend)
    .mockResolvedValueOnce({ assignments: [{ ...assignment, pending: true }], responses: [] })
    .mockResolvedValueOnce(sheet)
  render(<Evaluation studentId="child" />)
  fireEvent.click(await screen.findByRole('button', { name: en.observe }))
  fireEvent.click(await screen.findByRole('button', { name: en.cancelObservation }))
  await screen.findByRole('button', { name: en.observe })
  expect(schoolSend).toHaveBeenNthCalledWith(
    1,
    '/students/child/evaluation/assignments/a',
    'PUT',
    { enabled: true },
    expect.any(AbortSignal)
  )
  expect(schoolSend).toHaveBeenNthCalledWith(
    2,
    '/students/child/evaluation/assignments/a',
    'PUT',
    { enabled: false },
    expect.any(AbortSignal)
  )
})

it('distinguishes two assignments from the same book by their local due dates', async () => {
  const second = { ...assignment, assignment_id: 'later', deadline: '2026-11-23' }
  vi.mocked(schoolGet).mockResolvedValueOnce({ assignments: [assignment, second], responses: [] })
  vi.mocked(schoolSend).mockResolvedValueOnce({
    assignments: [assignment, { ...second, pending: true }],
    responses: [],
  })
  render(<Evaluation studentId="child" />)
  const section = (await screen.findByText('23.11.2026')).closest('section')!
  expect(screen.getByText('18.11.2026')).toHaveAttribute('datetime', assignment.deadline)
  fireEvent.click(within(section).getByRole('button', { name: en.observe }))
  expect(await within(section).findByRole('button', { name: en.cancelObservation })).toBeVisible()
  expect(schoolSend).toHaveBeenCalledWith(
    '/students/child/evaluation/assignments/later',
    'PUT',
    { enabled: true },
    expect.any(AbortSignal)
  )
})

it('clears private rows after a child change and ignores the earlier response', async () => {
  let finish!: (value: unknown) => void
  vi.mocked(schoolGet)
    .mockReturnValueOnce(
      new Promise(resolve => {
        finish = resolve
      })
    )
    .mockRejectedValueOnce(new Error('revoked'))
  const view = render(<Evaluation studentId="child" />)
  await waitFor(() => expect(schoolGet).toHaveBeenCalledTimes(1))
  view.rerender(<Evaluation studentId="other" />)
  expect(await screen.findByText(en.unavailable)).toBeVisible()
  await act(async () => finish(sheet))
  expect(screen.queryByText('a111')).toBeNull()
})

it('keeps Finnish and English keys in sync', () => {
  expect(Object.keys(en).sort()).toEqual(Object.keys(fi).sort())
  for (const text of [...Object.values(en), ...Object.values(fi)]) expect(text).toMatch(/\S/)
})
