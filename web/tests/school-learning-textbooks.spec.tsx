import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, expect, it, vi } from 'vitest'
import { initI18n } from '@/i18n/init'
import { en, fi } from '@/features/school-learning/textbooks/messages'
import { TextbookImporter } from '@/features/school-learning/textbooks/TextbookImporter'
import { NewBook } from '@/features/school-learning/textbooks/NewBook'
import { parseReferences } from '@/features/school-learning/textbooks/references'

beforeEach(() => {
  const i18n = initI18n('en')
  i18n.addResourceBundle('en', 'school-textbooks', en, true, true)
  i18n.addResourceBundle('fi', 'school-textbooks', fi, true, true)
  Object.defineProperties(URL, {
    createObjectURL: { value: vi.fn(() => 'blob:test'), configurable: true },
    revokeObjectURL: { value: vi.fn(), configurable: true },
  })
})

it('preserves both Finnish and English keys and handles discontinuous printed references', () => {
  expect(Object.keys(en).sort()).toEqual(Object.keys(fi).sort())
  expect(parseReferences('42–45, 43, 48, 49')).toEqual([42, 43, 44, 45, 48, 49])
  for (const invalid of ['0', '49–42', '12.4', '12,,13', '42-', '-1', '1-1001'])
    expect(parseReferences(invalid)).toBeNull()
})

it('retains the title after a missing subject, then sends one scoped book', async () => {
  const send = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValue(new Response(JSON.stringify({ book_id: 'book1' })))
  const done = vi.fn()
  render(<NewBook studentId="emma" onCreated={done} onCancel={() => {}} />)
  const title = screen.getByLabelText(en.bookTitle)
  fireEvent.change(title, { target: { value: 'Matematiikka 4' } })
  fireEvent.click(screen.getByRole('button', { name: en.create }))
  expect(screen.getByRole('alert')).toHaveTextContent(en.needSubject)
  expect(title).toHaveValue('Matematiikka 4')
  expect(send).not.toHaveBeenCalled()
  fireEvent.change(screen.getByLabelText(en.subject), { target: { value: 'mathematics' } })
  fireEvent.click(screen.getByRole('button', { name: en.create }))
  await waitFor(() => expect(done).toHaveBeenCalledWith('book1'))
  expect(JSON.parse(String(send.mock.calls[0][1]?.body))).toEqual({
    title: 'Matematiikka 4',
    student_id: 'emma',
    subject: 'mathematics',
    grade: 4,
    edition: '',
  })
})

it('keeps only the accepted order on retry after a lost response', async () => {
  const send = vi.spyOn(globalThis, 'fetch')
  const ok = () => new Response(JSON.stringify({ status: 'queued' }))
  send
    .mockResolvedValueOnce(ok())
    .mockRejectedValueOnce(new Error('offline'))
    .mockResolvedValueOnce(ok())
  const done = vi.fn()
  const view = render(<TextbookImporter bookId="book" onDone={done} onCancel={() => {}} />)
  const page = (name: string) => new File(['test'], name, { type: 'image/png' })
  fireEvent.change(screen.getByLabelText(en.chooseFiles), {
    target: { files: [page('bad.png'), page('first.png')] },
  })
  fireEvent.click(screen.getByLabelText('Move page 2 earlier'))
  fireEvent.change(screen.getByLabelText('Replace page 2'), {
    target: { files: [page('second.png')] },
  })
  expect(send).not.toHaveBeenCalled()
  expect(screen.getByRole('button', { name: en.send })).toBeDisabled()
  for (const image of screen.getAllByRole('img')) fireEvent.load(image)
  await waitFor(() => expect(screen.getByRole('button', { name: en.send })).toBeEnabled())
  fireEvent.click(screen.getByRole('button', { name: en.send }))
  expect(await screen.findByRole('alert')).toHaveTextContent(en.partial)
  fireEvent.click(screen.getByRole('button', { name: en.retryUpload }))
  await waitFor(() => expect(done).toHaveBeenCalledOnce())
  const calls = send.mock.calls.map(call => call[1]?.body as FormData)
  expect(calls.map(form => (form.get('file') as File).name)).toEqual([
    'first.png',
    'second.png',
    'second.png',
  ])
  expect(calls.map(form => form.get('position'))).toEqual(['0', '1', '1'])
  expect(calls[1].get('batch_id')).toBe(calls[2].get('batch_id'))
  expect(calls[1].get('item_id')).toBe(calls[2].get('item_id'))
  view.unmount()
  expect(URL.revokeObjectURL).toHaveBeenCalled()
})

it('preserves a completed image decode when reordering pages in the same frame', async () => {
  render(<TextbookImporter bookId="book" onDone={vi.fn()} onCancel={vi.fn()} />)
  const files = ['first.png', 'second.png'].map(f => new File(['test'], f, { type: 'image/png' }))
  fireEvent.change(screen.getByLabelText(en.chooseFiles), { target: { files } })
  const submit = screen.getByRole('button', { name: en.send })
  expect(submit).toBeDisabled()
  await act(async () => {
    for (const image of screen.getAllByRole('img')) fireEvent.load(image)
    await Promise.resolve()
    await Promise.resolve()
    fireEvent.click(screen.getByLabelText('Move page 2 earlier'))
  })
  expect(screen.getByText('1. second.png')).toBeVisible()
  expect(submit).toBeEnabled()
})

it('cancelled camera preview offers another file and never submits', () => {
  const send = vi.spyOn(globalThis, 'fetch')
  render(<TextbookImporter bookId="book" onDone={vi.fn()} onCancel={vi.fn()} />)
  const camera = screen.getByLabelText(en.capture)
  expect(camera).toHaveAttribute('capture', 'environment')
  fireEvent.change(camera, { target: { files: [] } })
  expect(screen.getByLabelText(en.chooseFiles)).toBeInTheDocument()
  expect(send).not.toHaveBeenCalled()
})

import { PageEditor } from '@/features/school-learning/textbooks/PageEditor'
import type { SchemaSchoolPage } from '@/contracts/generated/api'

const pending: SchemaSchoolPage = {
  page_id: 'p1',
  book_id: 'b',
  revision: 4,
  file_type: 'pdf',
  verified: false,
  locator: 5,
  conflicts: [],
  content: {
    printed: 42,
    chapter: 'Murtoluvut',
    exercises: '1',
    visuals: '',
    regions: [{ box: [0, 0, 1000, 1000], text: '1/?', section: 'A', concepts: [] }],
    issues: [{ code: 'denominator', box: [0, 100, 1000, 300] }],
  },
}

it('keeps printed numbers separate, and never auto-verifies corrected text', async () => {
  const send = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValue(new Response(JSON.stringify({ ...pending, revision: 5 })))
  const changed = vi.fn()
  render(<PageEditor page={pending} onDone={changed} onClose={vi.fn()} onReplace={vi.fn()} />)
  expect(screen.getByText('PDF position 5')).toBeInTheDocument()
  expect(screen.getByLabelText(en.printed)).toHaveValue(42)
  expect(screen.getByText(en.denominator)).toBeInTheDocument()
  expect(screen.getByRole('button', { name: en.confirm })).toBeDisabled()
  fireEvent.change(screen.getByLabelText(en.text), { target: { value: '1/3 vai 1/4?' } })
  fireEvent.click(screen.getByLabelText(en.resolved))
  fireEvent.click(screen.getByLabelText(en.unit_comparison))
  fireEvent.click(screen.getByRole('button', { name: en.save }))
  await waitFor(() => expect(changed).toHaveBeenCalledOnce())
  expect(send).toHaveBeenCalledOnce()
  const options = send.mock.calls[0][1]
  expect(options?.method).toEqual('PATCH')
  const payload = JSON.parse(String(options?.body))
  expect(payload.revision).toBe(4)
  expect(payload.content.issues).toEqual([])
  expect(payload.content.regions[0].concepts).toEqual(['unit_comparison'])
})

it('rejects stale approvals and shows a reload path', async () => {
  const send = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValue(
      new Response('{"detail":{"error_code":"ASSIGNMENT_SCOPE_CHANGED"}}', { status: 409 })
    )
  const changed = vi.fn()
  const clean = { ...pending, content: { ...pending.content, issues: [] } }
  render(<PageEditor page={clean} onDone={changed} onClose={vi.fn()} onReplace={vi.fn()} />)
  expect(screen.getByLabelText(en.verifiedSkill)).toBeDisabled()
  fireEvent.load(screen.getByRole('img', { name: en.original }))
  await waitFor(() => expect(screen.getByLabelText(en.verifiedSkill)).toBeEnabled())
  fireEvent.click(screen.getByLabelText(en.verifiedSkill))
  fireEvent.click(screen.getByRole('button', { name: en.confirm }))
  expect(await screen.findByRole('alert')).toHaveTextContent(en.conflict)
  expect(send).toHaveBeenCalledOnce()
  fireEvent.click(screen.getByRole('button', { name: en.retry }))
  expect(changed).toHaveBeenCalledOnce()
})

import { BookReview } from '@/features/school-learning/textbooks/BookReview'
import type { SchemaSchoolBookReview } from '@/contracts/generated/api'

const book: SchemaSchoolBookReview = {
  book: {
    book_id: 'b',
    edition: '',
    student_id: 'emma',
    title: 'Matematiikka 4',
    grade: 4,
    subject: 'mathematics',
    verified_count: 1,
    page_count: 2,
  },
  imports: [],
  expected: [42, 43, 44, 45],
  missing: [43, 45],
  pages: [
    pending,
    {
      ...pending,
      page_id: 'p2',
      verified: true,
      locator: 6,
      content: { ...pending.content, printed: 44, issues: [] },
    },
  ],
}

it('keeps a report link tied to its verified page revision after a retake', async () => {
  const fetcher = vi
    .spyOn(globalThis, 'fetch')
    .mockImplementation(async () => new Response(JSON.stringify(book)))
  render(<BookReview studentId="emma" bookId="b" pageId="p2" sourceRevision="3" />)
  expect(await screen.findByRole('alert')).toHaveTextContent(en.unavailable)
  expect(screen.queryByText(en.compare)).toBeNull()
  expect(fetcher).toHaveBeenCalledTimes(1)
  fireEvent.click(screen.getByText(en.close))
  fireEvent.click(screen.getByText('Page 44'))
  expect(screen.getByText(en.compare)).toBeInTheDocument()
})

it('opens the exact verified original and blocks a mismatched revision on refresh', async () => {
  let current = book
  vi.spyOn(globalThis, 'fetch').mockImplementation(
    async () => new Response(JSON.stringify(current))
  )
  render(<BookReview studentId="emma" bookId="b" pageId="p2" sourceRevision="4" />)
  expect(await screen.findByText(en.compare)).toBeInTheDocument()
  current = { ...book, pages: [{ ...book.pages[1], revision: 5 }] }
  fireEvent.focus(window)
  expect(await screen.findByRole('alert')).toHaveTextContent(en.unavailable)
  expect(screen.queryByText(en.compare)).toBeNull()
})

it('keeps printed pages and section filters when returning from review', async () => {
  vi.spyOn(globalThis, 'fetch').mockImplementation(async () => new Response(JSON.stringify(book)))
  render(<BookReview studentId="emma" bookId="b" />)
  expect(await screen.findByText('Missing pages • 43, 45')).toBeInTheDocument()
  expect(screen.getByText(en.pending)).toBeInTheDocument()
  expect(screen.getByText(en.verified)).toBeInTheDocument()
  expect(screen.getByText(en.denominator)).toBeInTheDocument()
  const search = screen.getByLabelText(en.search)
  fireEvent.change(search, { target: { value: '44' } })
  expect(screen.queryByText(en.pending)).toBeNull()
  fireEvent.click(screen.getByText('Page 44'))
  expect(screen.getByText(en.compare)).toBeInTheDocument()
  fireEvent.click(screen.getByText(en.close))
  expect(screen.getByLabelText(en.search)).toHaveValue('44')
  fireEvent.change(screen.getByLabelText(en.search), { target: { value: 'Murto' } })
  expect(screen.getByText(en.pending)).toBeInTheDocument()
  expect(screen.getByText(en.verified)).toBeInTheDocument()
})

it('rejects a book under another selected learner before showing its title or pages', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify(book)))
  render(<BookReview studentId="liisa" bookId="b" />)
  expect(await screen.findByRole('alert')).toHaveTextContent(en.failed)
  expect(screen.queryByText(book.book.title)).toBeNull()
  expect(screen.queryByText('Page 42')).toBeNull()
})

it('shows provider reconciliation and refreshes the job status without a manual reload', async () => {
  const send = vi.spyOn(globalThis, 'fetch')
  const job = { import_id: 'im', item_id: 'item', status: 'reconcile', attempts: 1, error: null }
  send
    .mockResolvedValueOnce(new Response(JSON.stringify({ ...book, imports: [job] })))
    .mockResolvedValueOnce(new Response(JSON.stringify({ ...job, status: 'queued' })))
    .mockResolvedValueOnce(
      new Response(JSON.stringify({ ...book, imports: [{ ...job, status: 'working' }] }))
    )
    .mockResolvedValueOnce(
      new Response(JSON.stringify({ ...book, imports: [{ ...job, status: 'review' }] }))
    )
  render(<BookReview studentId="emma" bookId="b" />)
  fireEvent.click(await screen.findByText(en.localReview))
  expect(await screen.findByText(en.working)).toBeInTheDocument()
  expect(await screen.findByText(en.review, {}, { timeout: 3000 })).toBeInTheDocument()
  expect(send.mock.calls[1][0]).toContain('/imports/im/reconcile')
})

it('prevents confirmation if the camera preview fails before loading', () => {
  const send = vi.spyOn(globalThis, 'fetch')
  render(<TextbookImporter bookId="book" onDone={vi.fn()} onCancel={vi.fn()} />)
  const file = new File(['invalid'], 'bad.png', { type: 'image/png' })
  fireEvent.change(screen.getByLabelText(en.capture), { target: { files: [file] } })
  fireEvent.error(screen.getByRole('img', { name: 'Preview 1' }))
  expect(screen.getByRole('alert')).toHaveTextContent(en.invalidPreview)
  expect(screen.getByRole('button', { name: en.send })).toBeDisabled()
  expect(send).not.toHaveBeenCalled()
})
