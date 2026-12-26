'use client'

import { useEffect, useRef, useState, type FormEvent } from 'react'
import Image from 'next/image'
import { AlertCircle, CheckCircle, Plus, Search } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import type {
  SchemaSchoolBookReview as Review,
  SchemaSchoolImport as Job,
  SchemaSchoolPage as Page,
} from '@/contracts/generated/api'
import { schoolGet, schoolSend } from '../api'
import { field } from './NewBook'
import { PageEditor, previewUrl } from './PageEditor'
import { TextbookImporter } from './TextbookImporter'
import { parseReferences } from './references'

function running(job: Job) {
  return ['queued', 'working', 'retry'].includes(job.status)
}

function ImportStatus({ jobs, refresh }: { jobs: readonly Job[]; refresh: () => void }) {
  const { t: label } = useTranslation('school-textbooks')
  const [busy, setBusy] = useState(false)
  const [failed, setFailed] = useState(false)
  const [history, setHistory] = useState(false)
  if (!jobs.length) return null
  async function act(job: Job, operation: 'cancel' | 'reconcile') {
    setBusy(true)
    setFailed(false)
    try {
      await schoolSend('/imports/' + encodeURIComponent(job.import_id) + '/' + operation, 'POST')
      refresh()
    } catch {
      setFailed(true)
    } finally {
      setBusy(false)
    }
  }
  return (
    <section className="space-y-2 rounded-xl border border-border bg-card p-4">
      <h3 className="font-semibold">{label('processing')}</h3>
      <ul className="space-y-2" aria-live="polite">
        {jobs.map((job, index) => {
          const key =
            job.status === 'failed' ? 'jobFailed' : job.status === 'retry' ? 'waiting' : job.status
          if (!history && index < jobs.length - 3 && ['review', 'cancelled'].includes(job.status))
            return null
          return (
            <li key={job.import_id} className="flex flex-wrap items-center gap-2 text-sm">
              <span>{index + 1}.</span>
              <span>{label(key)}</span>
              {running(job) && job.attempts > 0 && (
                <span className="text-muted-foreground">
                  {label('attempts', { n: job.attempts })}
                </span>
              )}
              {running(job) && (
                <button
                  type="button"
                  className="school-action"
                  disabled={busy}
                  onClick={() => void act(job, 'cancel')}
                >
                  {label('cancel')}
                </button>
              )}
              {job.status === 'reconcile' && (
                <button
                  type="button"
                  className="school-action"
                  disabled={busy}
                  onClick={() => void act(job, 'reconcile')}
                >
                  {label('localReview')}
                </button>
              )}
            </li>
          )
        })}
      </ul>
      {jobs.length > 3 && (
        <button
          type="button"
          className="school-action"
          aria-expanded={history}
          onClick={() => setHistory(v => !v)}
        >
          {label(history ? 'recent' : 'history')}
        </button>
      )}
      {failed && (
        <p role="alert">
          {label('failed')}{' '}
          <button type="button" className="school-action" onClick={refresh}>
            {label('retry')}
          </button>
        </p>
      )}
    </section>
  )
}

function ExpectedPages({ review, refresh }: { review: Review; refresh: () => void }) {
  const { t: label } = useTranslation('school-textbooks')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string>()
  const fieldRef = useRef<HTMLInputElement>(null)
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const printed = parseReferences(fieldRef.current?.value ?? '')
    if (!printed) {
      setError('invalidRange')
      fieldRef.current?.focus()
      return
    }
    setBusy(true)
    setError(undefined)
    try {
      await schoolSend(
        '/textbooks/' + encodeURIComponent(review.book.book_id) + '/expected',
        'PUT',
        { printed }
      )
      refresh()
    } catch {
      setError('failed')
    } finally {
      setBusy(false)
    }
  }
  return (
    <section className="rounded-xl border border-border bg-card p-4">
      <details>
        <summary className="min-h-11 cursor-pointer py-2 font-semibold">
          {label('expected')}
        </summary>
        <form className="space-y-2" onSubmit={submit}>
          <label>
            {label('references')}
            <input
              ref={fieldRef}
              className={field}
              aria-describedby="range-help"
              aria-invalid={!!error}
              defaultValue={review.expected.join(', ')}
            />
          </label>
          <p id="range-help" className="text-sm text-muted-foreground">
            {label('formatHint')}
          </p>
          <button type="submit" className="school-action" disabled={busy}>
            {label('check')}
          </button>
          {error && <p role="alert">{label(error)}</p>}
        </form>
      </details>
      {review.expected.length > 0 && (
        <p role="status">
          {review.missing.length
            ? label('missing', { pages: review.missing.join(', ') })
            : label('complete')}
        </p>
      )}
    </section>
  )
}

function PageCard({ page, open }: { page: Page; open: () => void }) {
  const { t: label } = useTranslation('school-textbooks')
  const [unavailable, setUnavailable] = useState(false)
  const Icon = page.verified ? CheckCircle : AlertCircle
  const warnings = [...page.content.issues, ...page.conflicts]
  return (
    <button
      type="button"
      className="flex min-w-0 flex-col gap-2 rounded-2xl border border-border bg-card p-3 text-left hover:bg-muted"
      onClick={open}
    >
      {unavailable ? (
        <span>{label('unavailable')}</span>
      ) : (
        <Image
          src={previewUrl(page, true)}
          alt=""
          unoptimized
          width={220}
          height={280}
          onError={() => setUnavailable(true)}
          className="h-40 w-full rounded-lg bg-muted object-contain"
        />
      )}
      <span className="text-lg font-semibold">
        {page.content.printed ? label('page', { n: page.content.printed }) : label('noNumber')}
      </span>
      <span className="break-all text-sm text-muted-foreground">
        {[page.content.chapter, ...page.content.regions.map(r => r.section)]
          .filter(Boolean)
          .join(' · ')}
      </span>
      <span className="flex items-center gap-2 font-medium">
        <Icon size={18} aria-hidden />
        {label(page.verified ? 'verified' : 'pending')}
      </span>
      {warnings.map((issue, index) => (
        <span className="text-sm" key={index}>
          {label(issue.code === 'printed' ? 'missingNumber' : issue.code)}
        </span>
      ))}
    </button>
  )
}

export function BookReview({
  studentId,
  bookId,
  pageId,
  sourceRevision,
}: {
  studentId: string
  bookId: string
  pageId?: string
  sourceRevision?: string
}) {
  const { t: label } = useTranslation('school-textbooks')
  const [review, setReview] = useState<Review>()
  const [failed, setFailed] = useState(false)
  const [version, setVersion] = useState(0)
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState(pageId)
  const [expected, setExpected] = useState(sourceRevision)
  const [adding, setAdding] = useState(false)
  const [replacement, setReplacement] = useState<Page>()
  const refresh = () => setVersion(v => v + 1)
  useEffect(() => {
    const controller = new AbortController()
    let timer: number | undefined
    const load = async () => {
      try {
        const data = await schoolGet<Review>(
          '/textbooks/' + encodeURIComponent(bookId) + '/pages',
          controller.signal
        )
        if (controller.signal.aborted) return
        if (data.book.student_id !== studentId || data.book.book_id !== bookId) throw new Error()
        setReview(data)
        setFailed(false)
        if (data.imports.some(running)) timer = window.setTimeout(() => void load(), 1100)
      } catch {
        if (controller.signal.aborted) return
        setReview(undefined)
        setFailed(true)
      }
    }
    void load()
    window.addEventListener('online', refresh)
    window.addEventListener('focus', refresh)
    return () => {
      controller.abort()
      window.clearTimeout(timer)
      window.removeEventListener('online', refresh)
      window.removeEventListener('focus', refresh)
    }
  }, [bookId, studentId, version])
  if (failed)
    return (
      <p role="alert">
        {label('failed')}{' '}
        <button type="button" className="school-action" onClick={refresh}>
          {label('retry')}
        </button>
      </p>
    )
  if (!review) return <p role="status">{label('loading')}</p>
  const { book, pages } = review
  const page = pages.find(
    candidate =>
      candidate.page_id === selected &&
      (expected === undefined || (candidate.verified && String(candidate.revision) === expected))
  )
  const needle = query.trim().toLocaleLowerCase('fi')
  const matches = pages.filter(
    ({ content }) =>
      !needle ||
      [content.printed ?? '', content.chapter, ...content.regions.map(r => r.section)].some(value =>
        String(value).toLocaleLowerCase('fi').includes(needle)
      )
  )
  function closeUpload() {
    setAdding(false)
    setReplacement(undefined)
  }
  return (
    <article className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <h2 className="break-words text-2xl font-semibold">{book.title}</h2>
          <p className="break-words text-sm text-muted-foreground">
            {[
              label('gradeFour'),
              label('mathematics'),
              book.edition,
              label('count', { done: book.verified_count, total: book.page_count }),
            ]
              .filter(Boolean)
              .join(' · ')}
          </p>
        </div>
        {!selected && !adding && (
          <button type="button" className="school-primary" onClick={() => setAdding(true)}>
            <Plus size={18} aria-hidden />
            {label('add')}
          </button>
        )}
      </div>
      {adding ? (
        <TextbookImporter
          bookId={bookId}
          replace={replacement}
          onCancel={closeUpload}
          onDone={() => {
            closeUpload()
            setSelected(undefined)
            refresh()
          }}
        />
      ) : selected ? (
        page ? (
          <PageEditor
            key={page.page_id + page.revision}
            page={page}
            onDone={() => {
              setExpected(undefined)
              refresh()
            }}
            onClose={() => setSelected(undefined)}
            onReplace={() => {
              setReplacement(page)
              setAdding(true)
            }}
          />
        ) : (
          <p role="alert">
            {label('unavailable')}{' '}
            <button type="button" className="school-action" onClick={() => setSelected(undefined)}>
              {label('close')}
            </button>
          </p>
        )
      ) : (
        <>
          <ImportStatus jobs={review.imports} refresh={refresh} />
          <ExpectedPages key={review.expected.join(',')} review={review} refresh={refresh} />
          {pages.length === 0 ? (
            !review.imports.some(running) && <p>{label('emptyBook')}</p>
          ) : (
            <>
              <div className="flex flex-wrap items-end justify-between gap-3">
                <h3 className="text-lg font-semibold">{label('pages')}</h3>
                <label className="min-w-0 sm:w-80">
                  <span className="flex items-center gap-2 text-sm">
                    <Search aria-hidden size={16} />
                    {label('search')}
                  </span>
                  <input
                    type="search"
                    className={field}
                    value={query}
                    onChange={event => setQuery(event.target.value)}
                  />
                </label>
              </div>
              {matches.length === 0 ? (
                <p role="status">{label('noResults')}</p>
              ) : (
                <div className="grid gap-3 min-[500px]:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
                  {matches.map(candidate => (
                    <PageCard
                      key={candidate.page_id + candidate.revision}
                      page={candidate}
                      open={() => {
                        setExpected(undefined)
                        setSelected(candidate.page_id)
                      }}
                    />
                  ))}
                </div>
              )}
            </>
          )}
        </>
      )}
    </article>
  )
}
