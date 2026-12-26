'use client'

import { useState, type FormEvent } from 'react'
import { useTranslation } from 'react-i18next'
import type { SchemaSchoolBook, SchemaSchoolBookInput } from '@/contracts/generated/api'
import { schoolSend } from '../api'

export const field =
  'mt-1 block w-full min-w-0 rounded-lg border border-border bg-background px-3 py-2 text-foreground'

export function NewBook({
  studentId,
  onCreated,
  onCancel,
}: {
  studentId: string
  onCreated: (id: string) => void
  onCancel: () => void
}) {
  const { t: label } = useTranslation('school-textbooks')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string>()
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy) return
    const form = event.currentTarget
    const data = new FormData(form)
    const title = String(data.get('title') ?? '').trim()
    const invalid = !title ? 'title' : data.get('subject') !== 'mathematics' ? 'subject' : null
    if (invalid) {
      setError(invalid)
      form.querySelector<HTMLElement>('[name=' + invalid + ']')?.focus()
      return
    }
    const payload: SchemaSchoolBookInput = {
      student_id: studentId,
      title,
      edition: String(data.get('edition') ?? '').trim(),
      grade: 4,
      subject: 'mathematics',
    }
    setBusy(true)
    try {
      const book = await schoolSend<SchemaSchoolBook>('/textbooks', 'POST', payload)
      onCreated(book.book_id)
    } catch {
      setError('failed')
    } finally {
      setBusy(false)
    }
  }
  return (
    <form
      className="space-y-4 rounded-2xl border border-border bg-card p-5"
      noValidate
      onSubmit={submit}
    >
      <h2 className="text-xl font-semibold">{label('newBook')}</h2>
      <div className="grid gap-4 sm:grid-cols-2">
        <label>
          {label('bookTitle')}
          <input
            required
            name="title"
            autoComplete="off"
            maxLength={150}
            className={field}
            aria-invalid={error === 'title'}
            aria-describedby={error === 'title' ? 'bookError' : undefined}
          />
        </label>
        <label>
          {label('edition')}
          <input name="edition" autoComplete="off" maxLength={80} className={field} />
        </label>
        <label>
          {label('grade')}
          <select name="grade" className={field}>
            <option value="4">{label('gradeFour')}</option>
          </select>
        </label>
        <label>
          {label('subject')}
          <select
            required
            className={field}
            name="subject"
            defaultValue=""
            aria-invalid={error === 'subject'}
            aria-describedby={error === 'subject' ? 'bookError' : undefined}
          >
            <option value="">{label('choose')}</option>
            <option value="mathematics">{label('mathematics')}</option>
          </select>
        </label>
      </div>
      {error && (
        <p id="bookError" role="alert">
          {label(error === 'title' ? 'needTitle' : error === 'subject' ? 'needSubject' : 'failed')}
        </p>
      )}
      <div className="flex flex-wrap gap-3">
        <button type="submit" className="school-primary" disabled={busy}>
          {label(busy ? 'saving' : 'create')}
        </button>
        <button type="button" className="school-action" disabled={busy} onClick={onCancel}>
          {label('cancel')}
        </button>
      </div>
    </form>
  )
}
