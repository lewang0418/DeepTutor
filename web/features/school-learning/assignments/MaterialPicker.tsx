'use client'

import Link from 'next/link'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import type {
  SchemaSchoolBookReview as Book,
  SchemaAssignmentSelection as Selection,
} from '@/contracts/generated/api'
import { field } from '../textbooks/NewBook'
import { textbookHref, type selectedMaterial } from './selection'

type Props = {
  review: Book
  selection: Selection
  setSelection: (next: Selection) => void
  range: string
  setRange: (value: string) => void
  preview: ReturnType<typeof selectedMaterial>
  submitted: boolean
}

function toggle<T>(values: readonly T[] | undefined, item: T) {
  const current = values ?? []
  return current.includes(item) ? current.filter(v => v !== item) : [...current, item]
}

export function MaterialPicker({
  review,
  selection,
  setSelection,
  range,
  setRange,
  preview,
  submitted,
}: Props) {
  const { t: label } = useTranslation('school-assignments')
  const [sections, setSections] = useState(false)
  const { book, pages } = review
  const chapters = Array.from(new Set(pages.map(page => page.content.chapter).filter(Boolean)))
  const problems = preview.issues.filter(issue => submitted || issue.code !== 'empty')
  return (
    <section id="selection" className="school-card" tabIndex={-1}>
      <h3 className="text-xl font-semibold">{label('selection')}</h3>
      <p className="break-all font-medium">{book.title}</p>
      <label className="school-option">
        <input
          type="checkbox"
          checked={selection.whole}
          onChange={event => setSelection({ ...selection, whole: event.target.checked })}
        />
        {label('whole')}
      </label>
      {!selection.whole && (
        <>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className={!sections ? 'school-primary' : 'school-action'}
              aria-pressed={!sections}
              onClick={() => setSections(false)}
            >
              {label('pageTab')}
            </button>
            <button
              type="button"
              className={sections ? 'school-primary' : 'school-action'}
              aria-pressed={sections}
              onClick={() => setSections(true)}
            >
              {label('sectionTab')}
            </button>
          </div>
          {!sections ? (
            <div className="space-y-3">
              <label className="block">
                {label('printRange')}
                <input
                  className={field}
                  value={range}
                  onChange={event => setRange(event.target.value)}
                  aria-invalid={problems.length > 0}
                  aria-describedby="range-help"
                />
              </label>
              <p id="range-help" className="text-sm text-muted-foreground">
                {label('rangeHint')}
              </p>
              <details>
                <summary className="cursor-pointer font-medium">{label('choosePages')}</summary>
                <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
                  {pages.map(page => {
                    const n = page.content.printed
                    if (!n || !page.verified)
                      return (
                        <Link
                          className="school-action"
                          key={page.page_id}
                          href={textbookHref(book.student_id, book.book_id, page.page_id)}
                        >
                          {n ? label('printed', { n }) : label('unknown')} · {label('needsReview')}
                        </Link>
                      )
                    return (
                      <label key={page.page_id} className="school-option">
                        <input
                          type="checkbox"
                          checked={!!selection.pages?.includes(n)}
                          onChange={() =>
                            setSelection({ ...selection, pages: toggle(selection.pages, n) })
                          }
                        />
                        {label('printed', { n })}
                      </label>
                    )
                  })}
                </div>
              </details>
            </div>
          ) : (
            <div className="space-y-3">
              {!!chapters.length && (
                <fieldset>
                  <legend className="font-medium">{label('chapters')}</legend>
                  {chapters.map(chapter => (
                    <label key={chapter} className="school-option break-all">
                      <input
                        type="checkbox"
                        checked={!!selection.chapters?.includes(chapter)}
                        onChange={() =>
                          setSelection({
                            ...selection,
                            chapters: toggle(selection.chapters, chapter),
                          })
                        }
                      />
                      {chapter}
                    </label>
                  ))}
                </fieldset>
              )}
              <fieldset>
                <legend className="font-medium">{label('sections')}</legend>
                <div className="max-h-80 space-y-1 overflow-auto p-1">
                  {pages
                    .filter(p => p.verified)
                    .flatMap(page =>
                      page.content.regions.map((region, index) => {
                        const refs = selection.regions ?? []
                        const item = { page_id: page.page_id, revision: page.revision, index }
                        const existing = refs.find(
                          r => r.page_id === item.page_id && r.index === index
                        )
                        return (
                          <label key={page.page_id + index} className="school-option break-all">
                            <input
                              type="checkbox"
                              checked={!!existing}
                              onChange={() =>
                                setSelection({
                                  ...selection,
                                  regions: existing
                                    ? refs.filter(r => r !== existing)
                                    : [...refs, item],
                                })
                              }
                            />
                            {label('printed', { n: page.content.printed })} ·{' '}
                            {region.section || label('individual', { n: index + 1 })}
                          </label>
                        )
                      })
                    )}
                </div>
              </fieldset>
            </div>
          )}
        </>
      )}
      <div role="status" className="rounded-xl bg-muted p-3">
        <p className="font-medium">{label('chosenCount', { n: preview.printed.length })}</p>
        <p>{preview.printed.join(', ')}</p>
      </div>
      {(preview.printed.length > 0 || preview.issues.some(issue => issue.code !== 'empty')) && (
        <button
          type="button"
          className="school-action"
          onClick={() => {
            setSelection({ whole: false })
            setRange('')
          }}
        >
          {label('clearSelection')}
        </button>
      )}
      {!!problems.length && (
        <div role="alert" className="space-y-2">
          {problems.map(({ code, printed }, index) => (
            <p key={index}>
              {label(code)} {printed}
            </p>
          ))}
        </div>
      )}
      {(!!problems.length || !preview.concepts.length) && (
        <Link className="school-action" href={textbookHref(book.student_id, book.book_id)}>
          {label('verify')}
        </Link>
      )}
    </section>
  )
}
