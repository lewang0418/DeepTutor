import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { beforeEach, expect, it, vi } from 'vitest'

import { initI18n } from '@/i18n/init'
import { ApiError } from '@/shared/api/errors'
import { schoolGet } from '@/features/school-learning/api'
import { FamilyOverview } from '@/features/school-learning/insights/FamilyOverview'
import { Recommendations } from '@/features/school-learning/insights/Recommendations'
import { en, fi } from '@/features/school-learning/insights/messages'
import { en as progressText } from '@/features/school-learning/mastery/messages'

import { sampleReport, pattern } from './fixtures/school-report'

vi.mock('@/features/school-learning/api', () => ({ schoolGet: vi.fn() }))

const child = (name: string) => ({
  name,
  student_id: name.toLowerCase(),
  permissions: ['view_reports'],
})
const students = [
  child('Emma'),
  child('Lee'),
  { ...child('Robin'), permissions: ['assign_materials'] },
]
const fetchReport = vi.mocked(schoolGet)
const denied = new ApiError({
  message: 'denied',
  code: 'ACCESS_DENIED',
  status: 403,
  scope: 'network',
  retryable: false,
})
const unavailable = new ApiError({
  message: 'offline',
  code: 'network_error',
  scope: 'network',
  retryable: true,
})

beforeEach(() => {
  const i18n = initI18n('en')
  i18n.addResourceBundle('en', 'school-insights', en)
  i18n.addResourceBundle('fi', 'school-insights', fi)
  i18n.addResourceBundle('en', 'school-mastery', progressText)
  fetchReport.mockReset()
})

it('isolates failed, empty, absent and authorised reports on a per-card retry', async () => {
  fetchReport.mockResolvedValueOnce(sampleReport('Emma')).mockRejectedValueOnce(unavailable)
  const lee = sampleReport('Lee')
  fetchReport.mockResolvedValueOnce({ ...lee, progress: { ...lee.progress, assignments: [] } })
  render(<FamilyOverview students={students} />)
  await screen.findByText('Emma · Matematiikka 4')
  expect(screen.queryByText('Robin')).toBeNull()
  expect(fetchReport).toHaveBeenCalledTimes(2)
  const emma = screen.getByRole('article', { name: 'Emma' })
  fireEvent.click(within(emma).getByText(en.inspect))
  expect(within(emma).getByText(progressText.insufficient)).toBeVisible()
  expect(within(emma).getByText('Correct · With maths support')).toBeVisible()
  const unavailableCard = screen.getByRole('article', { name: 'Lee' })
  expect(within(unavailableCard).getByRole('alert')).toHaveTextContent(en.failed)
  expect(screen.queryByText(en.noActivity)).toBeNull()
  fireEvent.click(within(unavailableCard).getByRole('button', { name: en.retry }))
  expect(await screen.findByText(en.noActivity)).toBeVisible()
  expect(within(emma).getByText(progressText.insufficient)).toBeVisible()
  expect(fetchReport).toHaveBeenCalledTimes(3)
  expect(fetchReport).toHaveBeenLastCalledWith('/students/lee/insights', expect.any(AbortSignal))
})

it('links only actual authorised material from the current objective', async () => {
  fetchReport.mockResolvedValueOnce(sampleReport('Emma')).mockResolvedValueOnce({
    ...sampleReport('Lee'),
    sources: [],
    can_edit: false,
    can_observe: false,
  })
  render(<FamilyOverview students={students} />)
  for (const name of ['Emma', 'Lee']) {
    const card = await screen.findByRole('article', { name })
    await within(card).findByText(name + ' · Matematiikka 4')
    fireEvent.click(within(card).getByText(en.inspect))
  }
  expect(screen.getByRole('link', { name: /Open original page 42/ })).toHaveAttribute(
    'href',
    '/school/parent/textbooks?student=emma&book=math&page=folio&revision=3'
  )
  expect(screen.getByRole('link', { name: en.observe })).toHaveAttribute(
    'href',
    '/school/parent/evaluation?student=emma'
  )
  expect(screen.queryByText(en.foldTitle)).toBeNull()
})

it('keeps new responses when a superseded request resolves, then hides revoked data', async () => {
  let finish!: (value: unknown) => void
  fetchReport
    .mockReturnValueOnce(
      new Promise(resolve => {
        finish = resolve
      })
    )
    .mockResolvedValueOnce(sampleReport('Emma', true))
    .mockRejectedValueOnce(unavailable)
    .mockRejectedValueOnce(denied)
  render(<FamilyOverview students={[students[0]]} />)
  await waitFor(() => expect(fetchReport).toHaveBeenCalledTimes(1))
  fireEvent(window, new Event('focus'))
  expect(await screen.findByText(en.foldTitle)).toBeVisible()
  await act(async () => finish(sampleReport('Emma')))
  expect(screen.getByText(en.foldTitle)).toBeVisible()
  fireEvent(window, new Event('focus'))
  await screen.findByText(en.interrupted)
  expect(screen.getByText('Emma · Matematiikka 4')).toBeVisible()
  fireEvent(window, new Event('focus'))
  await waitFor(() => expect(screen.queryByText('Emma · Matematiikka 4')).toBeNull())
  expect(screen.queryByRole('article', { name: 'Emma' })).toBeNull()
})

it('discards active and in-flight views after an account switch or mismatched response', async () => {
  let finish!: (value: unknown) => void
  fetchReport
    .mockResolvedValueOnce(sampleReport('Emma'))
    .mockReturnValueOnce(
      new Promise(resolve => {
        finish = resolve
      })
    )
    .mockResolvedValueOnce(sampleReport('Robin'))
  const view = render(<FamilyOverview students={[students[0]]} />)
  await screen.findByText('Emma · Matematiikka 4')
  fireEvent(window, new Event('focus'))
  fireEvent(window, new StorageEvent('storage', { key: 'deeptutor.authBoundary' }))
  expect(screen.queryByText('Emma · Matematiikka 4')).toBeNull()
  view.rerender(<FamilyOverview students={[students[1]]} />)
  await act(async () => finish(sampleReport('Emma')))
  await screen.findByText(en.failed)
  expect(screen.queryByText('Emma · Matematiikka 4')).toBeNull()
  expect(screen.queryByText('Robin · Matematiikka 4')).toBeNull()
})

it('offers one equal-strip activity, supporting evidence and safe actions, clearing on refresh', async () => {
  fetchReport
    .mockResolvedValueOnce(sampleReport('Emma', true))
    .mockResolvedValueOnce(sampleReport('Emma'))
  render(<Recommendations studentId="emma" />)
  await screen.findByText(en.foldTitle)
  expect(screen.getByText(pattern.goal)).toBeVisible()
  expect(screen.getByText(/larger denominator/)).toBeVisible()
  expect(screen.getByText(/later independent/)).toBeVisible()
  expect(screen.getByText(en.fold)).toBeVisible()
  fireEvent.click(screen.getByText(en.practise))
  expect(screen.getByText(en.ask)).toBeVisible()
  expect(screen.getByRole('link', { name: en.adjust })).toHaveAttribute(
    'href',
    '/school/parent/assignments?student=emma&assignment=textbook'
  )
  expect(screen.getByRole('link', { name: en.monitor })).toHaveAttribute('href', '/school/parent')
  fireEvent(window, new Event('focus'))
  expect(await screen.findByText(en.noPattern)).toBeVisible()
  expect(screen.queryByText(en.foldTitle)).toBeNull()
  expect(screen.queryByRole('link', { name: en.adjust })).toBeNull()
})

it('keeps monitoring available to a report-only parent and never uses an arbitrary path', async () => {
  fetchReport.mockResolvedValueOnce({ ...sampleReport('Emma', true), can_edit: false, sources: [] })
  const view = render(<Recommendations studentId="../emma" />)
  expect(fetchReport).not.toHaveBeenCalled()
  view.rerender(<Recommendations studentId="emma" />)
  await screen.findByText(en.foldTitle)
  expect(screen.queryByRole('link', { name: en.adjust })).toBeNull()
  expect(screen.getByRole('link', { name: en.monitor })).toBeVisible()
  expect(Object.keys(en).sort()).toEqual(Object.keys(fi).sort())
  expect(fi.fold).toContain('neljään')
})
