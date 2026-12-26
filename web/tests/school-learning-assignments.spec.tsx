import { AssignmentEditor } from '@/features/school-learning/assignments/AssignmentEditor'
import { selectedMaterial } from '@/features/school-learning/assignments/selection'
import type {
  SchemaSchoolBookReview,
  SchemaSchoolChild,
  SchemaAssignmentLibrary,
  SchemaAssignmentDetails,
  SchemaAssignmentPlan,
} from '@/contracts/generated/api'
import { TodayAssignments } from '@/features/school-learning/assignments/TodayAssignments'
import type { SchemaAssignmentSummary } from '@/contracts/generated/api'
import { act, fireEvent, render, renderHook, screen, waitFor } from '@testing-library/react'
import { beforeEach, expect, it, vi } from 'vitest'
import { useState } from 'react'
import { initI18n } from '@/i18n/init'
import { SourceViewer } from '@/features/school-learning/assignments/SourceViewer'
import { useLearningTime } from '@/features/school-learning/assignments/useLearningTime'
import { en, fi } from '@/features/school-learning/assignments/messages'
import * as lessons from '@/features/school-learning/lessons/messages'

beforeEach(() => {
  const i18n = initI18n('en')
  i18n.addResourceBundle('en', 'school-assignments', en, true, true)
  i18n.addResourceBundle('fi', 'school-assignments', fi, true, true)
  i18n.addResourceBundle('fi', 'school-lessons', lessons.fi)
  Object.defineProperties(URL, {
    createObjectURL: { value: vi.fn(() => 'blob:permitted'), configurable: true },
    revokeObjectURL: { value: vi.fn(), configurable: true },
  })
})

const balance = {
  allowance_seconds: 900,
  used_seconds: 300,
  remaining_seconds: 600,
  mode: 'limited',
  extension_seconds: 300,
  can_continue: false,
  stopped: false,
} as const
const source = () =>
  new Response('allowed', { headers: { 'X-School-Printed': '42', 'Content-Type': 'image/png' } })

it('opens the current region in Finnish, restores focus and preserves work on Escape', async () => {
  const send = vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(source())
  function Lesson() {
    const [active, setActive] = useState(false)
    return (
      <>
        <input aria-label="answer" />
        <button onClick={() => setActive(true)}>Open</button>
        {active && (
          <SourceViewer
            assignmentId="fractions"
            scopeVersion={2}
            pageId="p42"
            onClose={() => setActive(false)}
          />
        )}
      </>
    )
  }
  render(<Lesson />)
  const open = screen.getByText('Open')
  fireEvent.change(screen.getByLabelText('answer'), { target: { value: '1/3' } })
  open.focus()
  fireEvent.click(open)
  expect(await screen.findByText('Sivu 42')).toBeInTheDocument()
  expect(screen.getByText(fi.closeSource)).toHaveFocus()
  expect(send.mock.calls[0][0]).toContain(
    '/api/school/assignments/fractions/pages/p42/source?scope_version=2'
  )
  fireEvent.keyDown(screen.getByText(fi.closeSource), { key: 'Escape' })
  await waitFor(() => expect(open).toHaveFocus())
  expect(screen.getByLabelText('answer')).toHaveValue('1/3')
  expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:permitted')
})

it('requests only the authorised page as readable text and clears it after revocation', async () => {
  const invalid = vi.fn()
  const send = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(source())
    .mockResolvedValueOnce(
      new Response('1/3 vai 1/4?', {
        headers: { 'X-School-Printed': '42', 'Content-Type': 'text/plain; charset=utf-8' },
      })
    )
    .mockResolvedValueOnce(new Response(null, { status: 409 }))
  render(
    <SourceViewer
      assignmentId="fractions"
      scopeVersion={2}
      pageId="p42"
      onClose={vi.fn()}
      onUnavailable={invalid}
    />
  )
  expect(await screen.findByRole('region', { name: 'Selaa sivua 42' })).toHaveAttribute(
    'tabindex',
    '0'
  )
  fireEvent.click(screen.getByRole('button', { name: 'Näytä teksti' }))
  expect(await screen.findByText('1/3 vai 1/4?')).toHaveAttribute('aria-hidden', 'true')
  expect(screen.getByText('1 jaettuna luvulla 3 vai 1 jaettuna luvulla 4?')).toBeInTheDocument()
  expect(send.mock.calls[1][0]).toBe(send.mock.calls[0][0])
  expect(new Headers(send.mock.calls[1][1]?.headers).get('Accept')).toBe('text/plain')
  fireEvent(window, new Event('focus'))
  expect(await screen.findByRole('alert')).toHaveTextContent(fi.sourceUnavailable)
  expect(screen.queryByText('1/3 vai 1/4?')).toBeNull()
  expect(invalid).toHaveBeenCalledOnce()
})

it('removes a revoked original when returning to the document', async () => {
  const invalid = vi.fn()
  vi.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(source())
    .mockResolvedValue(new Response(null, { status: 409 }))
  render(
    <SourceViewer
      assignmentId="fractions"
      scopeVersion={1}
      pageId="p45"
      onClose={vi.fn()}
      onUnavailable={invalid}
    />
  )
  expect(await screen.findByRole('img')).toBeInTheDocument()
  fireEvent(window, new Event('focus'))
  expect(await screen.findByRole('alert')).toHaveTextContent(fi.sourceUnavailable)
  expect(screen.queryByRole('img')).toBeNull()
  expect(invalid).toHaveBeenCalledOnce()
  expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:permitted')
})

it('sends heartbeat identity and activity only, retires the device on close', async () => {
  const send = vi
    .spyOn(globalThis, 'fetch')
    .mockImplementation(async () => new Response(JSON.stringify(balance)))
  const { result, unmount } = renderHook(() => useLearningTime('fractions', 3, true))
  await waitFor(() => expect(result.current.balance).toEqual(balance))
  const first = send.mock.calls[0]
  expect(first[0]).toContain('/assignments/fractions/heartbeat')
  const body = JSON.parse(String(first[1]?.body))
  expect(body).toEqual({ device_id: expect.any(String), scope_version: 3, active: true })
  await act(async () => result.current.refresh())
  expect(send.mock.calls.at(-1)?.[0]).toContain('/assignments/fractions/time?scope_version=3')
  unmount()
  expect(JSON.parse(String(send.mock.calls.at(-1)?.[1]?.body))).toEqual({ ...body, active: false })
})

it('asks for voluntary continuation and reports a stale assignment safely', async () => {
  const send = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(
      new Response(
        JSON.stringify({ ...balance, remaining_seconds: 0, can_continue: true, stopped: true })
      )
    )
    .mockResolvedValueOnce(new Response(JSON.stringify({ ...balance, remaining_seconds: 300 })))
    .mockResolvedValueOnce(new Response(null, { status: 409 }))
  const { result } = renderHook(() => useLearningTime('fractions', 1, false))
  await waitFor(() => expect(result.current.balance?.can_continue).toBe(true))
  await act(async () => result.current.resume())
  expect(result.current.balance?.remaining_seconds).toBe(300)
  expect(send.mock.calls[1][0]).toContain('/assignments/fractions/continue')
  await act(async () => result.current.refresh())
  expect(result.current.error).toBe(true)
  expect(result.current.balance).toBeNull()
})

const book: SchemaSchoolBookReview = {
  book: {
    student_id: 'emma',
    book_id: 'b',
    title: 'Matematiikka 4',
    grade: 4,
    subject: 'mathematics',
    edition: '',
    verified_count: 8,
    page_count: 8,
  },
  imports: [],
  expected: [],
  missing: [],
  pages: Array.from({ length: 8 }, (_, index) => ({
    page_id: 'p' + index,
    book_id: 'b',
    file_type: 'pdf',
    locator: index + 5,
    verified: true,
    revision: 3,
    conflicts: [],
    content: {
      printed: 42 + index,
      chapter: index < 4 ? 'Luku 3' : 'Luku 4',
      issues: [],
      visuals: '',
      exercises: '',
      regions: [
        {
          box: [0, 0, 1000, 500],
          section: 'Vertailu',
          text: '1/3 vai 1/4?',
          concepts: ['unit_comparison'],
        },
        {
          box: [0, 500, 1000, 1000],
          section: 'Samanarvoiset',
          text: '2/4 = 1/2',
          concepts: ['equivalence'],
        },
      ],
    },
  })),
}
const student: SchemaSchoolChild = {
  student_id: 'emma',
  name: 'Emma',
  permissions: ['assign_materials', 'manage_learning_time'],
}
const library: SchemaAssignmentLibrary = {
  english: true,
  daily_minutes: 15,
  assignments: [],
  goals: [
    {
      concept: 'unit_comparison',
      goal: 'Osaan verrata yksikkömurtolukuja ja perustella vastaukseni.',
    },
    { concept: 'equivalence', goal: 'Osaan tunnistaa samansuuruiset murtoluvut kuvasta.' },
  ],
}
const plan: SchemaAssignmentPlan = {
  selection: { whole: false, pages: [42, 43] },
  goals: [library.goals[0]],
  deadline: '2027-01-08',
  target: 3,
  recall_days: 2,
  english: true,
  policy: { allowance_seconds: 900, mode: 'strict', extension_seconds: 0 },
}
const draft: SchemaAssignmentDetails = {
  assignment_id: 'a',
  student_id: 'emma',
  book_id: 'b',
  book_title: book.book.title,
  version: 1,
  scope_version: 0,
  plan,
  status: 'draft',
  issues: [],
  references: [42, 43].map((printed, index) => ({
    printed,
    revision: 3,
    page_id: 'p' + index,
    sections: ['Vertailu', 'Samanarvoiset'],
  })),
  overdue: false,
}

it('deduplicates intersecting pages and exposes only the chosen section skills', () => {
  const selected = selectedMaterial(book, { whole: false, pages: [45] }, '42–49')
  expect(selected.printed).toEqual([42, 43, 44, 45, 46, 47, 48, 49])
  expect(selected.issues).toEqual([])
  const section = selectedMaterial(
    book,
    { whole: false, regions: [{ page_id: 'p0', index: 0, revision: 3 }] },
    ''
  )
  expect(section.concepts).toEqual(['unit_comparison'])
  expect(section.printed).toEqual([42])
  expect(selectedMaterial(book, { whole: false }, '49-42').issues[0].code).toBe('invalidRange')
  const incomplete = {
    ...book,
    pages: book.pages.map((p, i) => (i === 3 ? { ...p, verified: false } : p)),
  }
  expect(
    selectedMaterial(incomplete, { whole: false }, '42–50')
      .issues.map(i => i.printed)
      .sort()
  ).toEqual([45, 50])
})

it('preserves the protected material while editing and offers only explicit confirmation after preview', async () => {
  const reply = (value: unknown) => new Response(JSON.stringify(value))
  const send = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(reply(draft))
    .mockResolvedValueOnce(reply({ ...draft, preview_id: 'key' }))
    .mockResolvedValueOnce(reply({ ...draft, status: 'published', scope_version: 1, version: 2 }))
  const done = vi.fn()
  render(
    <AssignmentEditor
      student={student}
      review={book}
      library={library}
      onSaved={vi.fn()}
      onDone={done}
      onCancel={vi.fn()}
      onReload={vi.fn()}
    />
  )
  expect(screen.getByLabelText(en.allowance)).toHaveValue(15)
  fireEvent.change(screen.getByLabelText(en.printRange), { target: { value: '42-43' } })
  fireEvent.click(screen.getByRole('button', { name: en.sectionTab }))
  expect(screen.getByText('2 distinct pages')).toBeInTheDocument()
  fireEvent.click(screen.getByRole('button', { name: en.pageTab }))
  expect(screen.getByLabelText(en.printRange)).toHaveValue('42-43')
  fireEvent.change(screen.getByLabelText(en.unit_comparison), {
    target: { value: library.goals[0].goal },
  })
  fireEvent.change(screen.getByLabelText(en.target), { target: { value: '3' } })
  fireEvent.change(screen.getByLabelText(en.deadline), { target: { value: '2027-01-08' } })
  fireEvent.click(screen.getByRole('button', { name: en.check }))
  expect(await screen.findByText(en.chooseMode)).toBeInTheDocument()
  expect(send).not.toHaveBeenCalled()
  fireEvent.click(screen.getByRole('radio', { name: en.strict }))
  fireEvent.click(screen.getByRole('button', { name: en.check }))
  const publish = await screen.findByRole('button', { name: en.confirm })
  expect(send).toHaveBeenCalledTimes(2)
  expect(screen.getByText(en.boundary)).toBeInTheDocument()
  const data = JSON.parse(String(send.mock.calls[0][1]?.body))
  expect(data.plan).toMatchObject({
    target: 3,
    deadline: '2027-01-08',
    goals: plan.goals,
    policy: plan.policy,
  })
  fireEvent.click(publish)
  await waitFor(() => expect(done).toHaveBeenCalledOnce())
  expect(JSON.parse(String(send.mock.calls[2][1]?.body))).toEqual({ version: 1, preview_id: 'key' })
})

it('keeps stale and cancelled modifications away from the student', async () => {
  const send = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(new Response('{}', { status: 409 }))
  const cancel = vi.fn()
  const reload = vi.fn()
  render(
    <AssignmentEditor
      student={student}
      review={book}
      library={library}
      current={{ ...draft, status: 'published', scope_version: 1 }}
      onSaved={vi.fn()}
      onDone={vi.fn()}
      onCancel={cancel}
      onReload={reload}
    />
  )
  fireEvent.change(screen.getByLabelText(en.printRange), { target: { value: '42' } })
  fireEvent.click(screen.getByRole('button', { name: en.reviewReduction }))
  expect(await screen.findByRole('alert')).toHaveTextContent(en.conflict)
  fireEvent.click(screen.getByRole('button', { name: en.reload }))
  expect(reload).toHaveBeenCalledOnce()
  fireEvent.click(screen.getByRole('button', { name: en.cancel }))
  expect(cancel).toHaveBeenCalledOnce()
  expect(send).toHaveBeenCalledOnce()
})

const assignment: SchemaAssignmentSummary = {
  assignment_id: 'a',
  scope_version: 1,
  book_title: book.book.title,
  deadline: '2027-01-08',
  overdue: true,
  subject: 'mathematics',
  english: true,
  balance,
  objectives: [{ ...library.goals[0], target: 3, objective_id: 'o', recall_days: 2 }],
  references: draft.references,
}

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn() }) }))

function serveAssignment(detail: SchemaAssignmentSummary) {
  vi.spyOn(globalThis, 'fetch').mockImplementation(async url => {
    if (String(url).includes('/sessions')) {
      return Response.json([
        {
          objective_id: 'o',
          objective: detail.objectives[0].goal,
          status: 'new',
          session_id: null,
          completed: 0,
          total: 6,
          scope_version: 1,
          can_continue: false,
        },
      ])
    }
    return Response.json(detail)
  })
}

it('keeps Finnish goals, local dates and the authorised list filter on return', async () => {
  serveAssignment({ ...assignment, balance: { ...balance, remaining_seconds: 540 } })
  render(
    <TodayAssignments
      assignments={[
        assignment,
        { ...assignment, assignment_id: 'b', book_title: 'Toinen kirja', overdue: false },
      ]}
    />
  )
  expect(screen.getByText('Toinen kirja')).toBeInTheDocument()
  fireEvent.change(screen.getByLabelText(fi.filter), { target: { value: 'overdue' } })
  expect(screen.queryByText('Toinen kirja')).toBeNull()
  expect(screen.getByText(library.goals[0].goal)).toBeInTheDocument()
  expect(await screen.findByRole('button', { name: 'Aloita' })).toBeVisible()
  expect(screen.getByText(/Osaamistavoite · 3/)).toBeInTheDocument()
  expect(screen.getByText(/15 min päivässä · Rajattu lisäaika/)).toBeInTheDocument()
  fireEvent.click(screen.getByRole('button', { name: fi.details }))
  expect(await screen.findByText('8.1.2027')).toBeInTheDocument()
  expect(screen.getByText('Tänään jäljellä 9 min')).toBeInTheDocument()
  expect(screen.getByText(fi.boundary)).toBeInTheDocument()
  fireEvent.click(screen.getByRole('button', { name: fi.back }))
  expect(screen.getByLabelText(fi.filter)).toHaveValue('overdue')
})

it('removes old details when an authoritative refresh stops listing a task', async () => {
  serveAssignment(assignment)
  const page = render(<TodayAssignments assignments={[assignment]} />)
  fireEvent.click(screen.getByRole('button', { name: fi.details }))
  expect(await screen.findByText(fi.boundary)).toBeInTheDocument()
  page.rerender(<TodayAssignments assignments={[]} />)
  expect(screen.queryByText(library.goals[0].goal)).toBeNull()
  expect(screen.queryByText(assignment.book_title)).toBeNull()
})

it('highlights one visible goal, preferring unfinished work and identifying each action', async () => {
  const other = { ...assignment, assignment_id: 'b', book_title: 'Toinen kirja', overdue: false }
  const done = { ...assignment, assignment_id: 'done' }
  const limit = { ...assignment, assignment_id: 'limit' }
  const requests = vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    const path = String(url)
    if (init?.method === 'POST') return Response.json({ session_id: 'approved' })
    if (!path.includes('/sessions')) return Response.json(assignment)
    const status = path.includes('done/') ? 'completed' : path.includes('limit/') ? 'limit' : 'new'
    return Response.json(
      ['Vertaa', 'Perustele'].map((objective, index) => ({
        objective_id: 'o' + index,
        objective,
        status: path.includes('/b/') && index ? 'ongoing' : status,
        session_id: status === 'completed' ? 'closed' : null,
        completed: status === 'completed' ? 6 : 0,
        total: 6,
        scope_version: 1,
        can_continue: false,
      }))
    )
  })
  const { container } = render(<TodayAssignments assignments={[done, limit, assignment, other]} />)
  const primary = () => container.querySelectorAll('button.bg-primary')
  const resume = await screen.findByRole('button', { name: 'Jatka' })
  await waitFor(() => expect(primary()).toHaveLength(1))
  expect(primary()[0]).toBe(resume)
  expect(resume).toHaveAccessibleDescription('Toinen kirja · 8.1.2027 · Perustele')
  fireEvent.click(resume)
  await waitFor(() =>
    expect(requests).toHaveBeenCalledWith(
      expect.stringContaining('/b/sessions'),
      expect.objectContaining({
        method: 'POST',
        body: expect.stringContaining('"objective_id":"o1"'),
      })
    )
  )
  fireEvent.change(screen.getByLabelText(fi.filter), { target: { value: 'overdue' } })
  await waitFor(() => expect(primary()).toHaveLength(1))
  expect(primary()[0]).toHaveAccessibleDescription(assignment.book_title + ' · 8.1.2027 · Vertaa')
  fireEvent.click(screen.getAllByRole('button', { name: fi.details })[2])
  await screen.findByText(fi.boundary)
  await waitFor(() => expect(primary()).toHaveLength(1))
  expect(screen.getAllByRole('button', { name: 'Aloita' })).toHaveLength(2)
  expect(primary()[0]).toHaveAccessibleDescription(assignment.book_title + ' · 8.1.2027 · Vertaa')
})
