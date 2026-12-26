'use client'

import { useState } from 'react'
import { useSearchParams } from 'next/navigation'
import Link from 'next/link'
import { useTranslation } from 'react-i18next'
import { ChevronLeft, Plus } from 'lucide-react'
import type {
  SchemaSchoolBook as Book,
  SchemaSchoolBookReview as Pages,
  SchemaSchoolChild as Child,
  SchemaAssignmentDetails as Assignment,
  SchemaAssignmentLibrary as Library,
} from '@/contracts/generated/api'
import { Resource } from '../parent/Resource'
import { MaterialParent } from '../textbooks/MaterialParent'
import { field } from '../textbooks/NewBook'
import { AssignmentEditor } from './AssignmentEditor'
import { AssignmentFacts, PrintedReferences, dateLabel } from './AssignmentFacts'
import { textbookHref } from './selection'

function BookChooser({
  student,
  onChoose,
  onCancel,
}: {
  student: Child
  onChoose: (id: string) => void
  onCancel: () => void
}) {
  const { t: label } = useTranslation('school-assignments')
  return (
    <section className="school-card">
      <h2 className="text-xl font-semibold">{label('newHeading')}</h2>
      <Resource<Book[]> path={'/textbooks?student_id=' + encodeURIComponent(student.student_id)}>
        {books => (
          <>
            {books.length ? (
              <ul className="space-y-3">
                {books.map(book => (
                  <li
                    key={book.book_id}
                    className="flex flex-wrap items-center justify-between gap-3"
                  >
                    <div className="min-w-0">
                      <p className="break-all font-medium">{book.title}</p>
                      <p className="text-sm text-muted-foreground">
                        {book.edition} · {book.verified_count}/{book.page_count}
                      </p>
                    </div>
                    {book.verified_count ? (
                      <button
                        type="button"
                        className="school-primary"
                        onClick={() => onChoose(book.book_id)}
                      >
                        {label('choose')}
                      </button>
                    ) : (
                      <Link
                        className="school-action"
                        href={textbookHref(student.student_id, book.book_id)}
                      >
                        {label('verify')}
                      </Link>
                    )}
                  </li>
                ))}
              </ul>
            ) : (
              <div className="space-y-3">
                <p>{label('noneBooks')}</p>
                <Link
                  className="school-action"
                  href={
                    '/school/parent/textbooks?student=' + encodeURIComponent(student.student_id)
                  }
                >
                  {label('textbooks')}
                </Link>
              </div>
            )}
          </>
        )}
      </Resource>
      <button type="button" className="school-action" onClick={onCancel}>
        {label('cancel')}
      </button>
    </section>
  )
}

type EditState = { book: string; assignment?: string }
function AssignmentDesk({
  student,
  library,
  reload,
}: {
  student: Child
  library: Library
  reload: () => void
}) {
  const { t: label } = useTranslation('school-assignments')
  const params = useSearchParams()
  const direct = params.get('assignment')
  const initial = library.assignments.find(item => item.assignment_id === direct)
  const [records, setRecords] = useState(library.assignments)
  const [edit, setEdit] = useState<EditState | undefined>(
    initial
      ? { book: initial.book_id, assignment: initial.assignment_id }
      : direct
        ? { book: '', assignment: direct }
        : undefined
  )
  const [choosing, setChoosing] = useState(false)
  const [notice, setNotice] = useState('')
  const [status, setStatus] = useState('')
  const [subject, setSubject] = useState('')
  const close = () => {
    setEdit(undefined)
    setChoosing(false)
  }
  const save = (updated: Assignment) =>
    setRecords(list => [
      updated,
      ...list.filter(item => item.assignment_id !== updated.assignment_id),
    ])
  const current = records.find(item => item.assignment_id === edit?.assignment)
  if (choosing)
    return (
      <BookChooser
        student={student}
        onCancel={close}
        onChoose={book => {
          setChoosing(false)
          setEdit({ book })
        }}
      />
    )
  if (edit) {
    if (edit.assignment && !current)
      return (
        <div role="alert">
          {label('failed')}{' '}
          <button type="button" className="school-action" onClick={close}>
            {label('back')}
          </button>
        </div>
      )
    return (
      <div className="space-y-4">
        <button type="button" className="school-action" onClick={close}>
          <ChevronLeft size={18} aria-hidden />
          {label('back')}
        </button>
        {current?.status === 'published' && current.plan.deadline && current.plan.policy && (
          <section className="school-card">
            <h2 className="text-xl font-semibold">
              {current.book_title} · {label('published')}
            </h2>
            {current.plan.goals?.map(goal => (
              <p key={goal.concept} lang="fi">
                {goal.goal}
              </p>
            ))}
            <p>
              {label('target')} · {label('level' + current.plan.target)}
            </p>
            <AssignmentFacts
              date={current.plan.deadline}
              english={current.plan.english}
              policy={current.plan.policy}
              overdue={current.overdue}
            />
            <PrintedReferences references={current.references} />
          </section>
        )}
        <Resource<Pages> path={'/textbooks/' + encodeURIComponent(edit.book) + '/pages'}>
          {review =>
            review.book.student_id !== student.student_id ? (
              <p role="alert">{label('failed')}</p>
            ) : (
              <AssignmentEditor
                review={review}
                library={library}
                student={student}
                current={current}
                onCancel={close}
                onReload={reload}
                onSaved={save}
                onDone={updated => {
                  save(updated)
                  setNotice(updated.scope_version > 1 ? 'reduced' : 'ready')
                  close()
                }}
              />
            )
          }
        </Resource>
      </div>
    )
  }
  const visible = records.filter(
    item => (!status || status === item.status) && (!subject || subject === 'mathematics')
  )
  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-end gap-3">
        <label className="min-w-0 flex-1">
          {label('subject')}
          <select
            className={field}
            value={subject}
            onChange={event => setSubject(event.target.value)}
          >
            <option value="">{label('all')}</option>
            <option value="mathematics">{label('mathematics')}</option>
          </select>
        </label>
        <label className="min-w-0 flex-1">
          {label('status')}
          <select
            className={field}
            value={status}
            onChange={event => setStatus(event.target.value)}
          >
            <option value="">{label('all')}</option>
            <option value="draft">{label('draft')}</option>
            <option value="published">{label('published')}</option>
          </select>
        </label>
        <button
          type="button"
          className="school-primary w-full sm:w-auto"
          onClick={() => {
            setNotice('')
            setChoosing(true)
          }}
        >
          <Plus size={18} aria-hidden />
          {label('new')}
        </button>
      </div>
      {notice && <p role="status">{label(notice)}</p>}
      {!visible.length && (
        <p className="rounded-2xl border border-dashed border-border p-8 text-center">
          {label('none')}
        </p>
      )}
      <ul className="grid gap-3 sm:grid-cols-2">
        {visible.map(item => (
          <li key={item.assignment_id} className="school-card min-w-0">
            <p className="text-sm text-muted-foreground">
              {label(item.status)} · {label('mathematics')}
              {item.issues.length ? ' · ' + label('needsReview') : ''}
            </p>
            <h2 className="break-all text-lg font-semibold">{item.book_title}</h2>
            {item.plan.goals?.map(goal => (
              <p key={goal.concept} lang="fi">
                {goal.goal}
              </p>
            ))}
            <p>
              {label('chosenCount', { n: item.references.length })}
              {item.plan.deadline && (
                <>
                  {' '}
                  · <time dateTime={item.plan.deadline}>{dateLabel(item.plan.deadline)}</time>
                  {item.overdue ? ' · ' + label('overdue') : ''}
                </>
              )}
            </p>
            <button
              type="button"
              className="school-action"
              onClick={() => {
                setNotice('')
                setEdit({ book: item.book_id, assignment: item.assignment_id })
              }}
            >
              {label(item.status === 'draft' ? 'revise' : 'reviewDetails')}
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}

export function ParentAssignments() {
  const { t: label } = useTranslation('school-assignments')
  return (
    <MaterialParent title={label('title')}>
      {student => (
        <Resource<Library>
          path={'/students/' + encodeURIComponent(student.student_id) + '/assignments'}
        >
          {(library, reload) => (
            <AssignmentDesk library={library} student={student} reload={reload} />
          )}
        </Resource>
      )}
    </MaterialParent>
  )
}
