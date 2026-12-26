'use client'

import { useState } from 'react'
import Link from 'next/link'
import { useSearchParams, useRouter } from 'next/navigation'
import { useTranslation } from 'react-i18next'
import { BookOpen, ChevronLeft, Plus } from 'lucide-react'
import type { SchemaSchoolBook } from '@/contracts/generated/api'
import { LearningCard } from '@/components/learning/LearningCard'
import { Resource } from '../parent/Resource'
import { BookReview } from './BookReview'
import { MaterialParent } from './MaterialParent'
import { NewBook, field } from './NewBook'

function Shelf({ studentId }: { studentId: string }) {
  const { t: label } = useTranslation('school-textbooks')
  const params = useSearchParams()
  const router = useRouter()
  const [creating, setCreating] = useState(false)
  const bookId = params.get('book')
  const [grade, setGrade] = useState('')
  const [subject, setSubject] = useState('')
  const path = '/school/parent/textbooks?student=' + encodeURIComponent(studentId)
  const href = (id: string) => path + '&book=' + encodeURIComponent(id)
  const query = new URLSearchParams({ student_id: studentId })
  if (grade) query.set('grade', grade)
  if (subject) query.set('subject', subject)
  if (bookId)
    return (
      <div className="space-y-4">
        <Link href={path} className="school-action">
          <ChevronLeft size={18} aria-hidden />
          {label('shelf')}
        </Link>
        <BookReview
          key={JSON.stringify([studentId, bookId, params.get('page'), params.get('revision')])}
          studentId={studentId}
          bookId={bookId}
          pageId={params.get('page') ?? undefined}
          sourceRevision={params.get('revision') ?? undefined}
        />
      </div>
    )
  if (creating)
    return (
      <NewBook
        studentId={studentId}
        onCancel={() => setCreating(false)}
        onCreated={id => {
          setCreating(false)
          router.push(href(id))
        }}
      />
    )
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end gap-3">
        <label className="min-w-0 flex-1">
          {label('grade')}
          <select className={field} value={grade} onChange={event => setGrade(event.target.value)}>
            <option value="">{label('allGrades')}</option>
            <option value="4">{label('gradeFour')}</option>
          </select>
        </label>
        <label className="min-w-0 flex-1">
          {label('subject')}
          <select
            className={field}
            value={subject}
            onChange={event => setSubject(event.target.value)}
          >
            <option value="">{label('allSubjects')}</option>
            <option value="mathematics">{label('mathematics')}</option>
          </select>
        </label>
        <button
          type="button"
          className="school-primary w-full sm:w-auto"
          onClick={() => setCreating(true)}
        >
          <Plus size={18} aria-hidden />
          {label('newBook')}
        </button>
      </div>
      <Resource<SchemaSchoolBook[]> path={'/textbooks?' + query.toString()}>
        {books =>
          books.length ? (
            <div className="grid gap-3 sm:grid-cols-2">
              {books.map(book => (
                <LearningCard
                  key={book.book_id}
                  title={book.title}
                  href={href(book.book_id)}
                  icon={<BookOpen aria-hidden size={22} />}
                  progress={book.page_count ? book.verified_count / book.page_count : 0}
                  subtitle={
                    <>
                      {[label('gradeFour'), label('mathematics'), book.edition]
                        .filter(Boolean)
                        .join(' · ')}
                      <br />
                      {label('count', { done: book.verified_count, total: book.page_count })}
                    </>
                  }
                />
              ))}
            </div>
          ) : (
            <div className="space-y-3 rounded-2xl border border-dashed border-border px-6 py-10 text-center">
              <BookOpen className="mx-auto text-muted-foreground" aria-hidden size={32} />
              <p>{label('empty')}</p>
            </div>
          )
        }
      </Resource>
    </div>
  )
}

export function Textbooks() {
  const { t: label } = useTranslation('school-textbooks')
  return (
    <MaterialParent title={label('title')}>
      {student => <Shelf studentId={student.student_id} />}
    </MaterialParent>
  )
}
