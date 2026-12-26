'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import Link from 'next/link'
import dynamic from 'next/dynamic'
import { BookOpen, ChevronLeft } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import type { SchemaAssignmentSummary as Assignment } from '@/contracts/generated/api'
import { schoolGet } from '../api'
import { StartLessons, type LessonPriority, type LessonAction } from '../lessons/StartLesson'
import { field } from '../textbooks/NewBook'
import { AssignmentFacts, dateLabel } from './AssignmentFacts'

const SourceViewer = dynamic(() => import('./SourceViewer').then(mod => mod.SourceViewer))

function AssignmentGoals({ assignment, ...actions }: { assignment: Assignment } & LessonPriority) {
  return (
    <StartLessons
      assignmentId={assignment.assignment_id}
      context={assignment.book_title + ' · ' + dateLabel(assignment.deadline)}
      {...actions}
    >
      <ul className="space-y-2">
        {assignment.objectives.map(goal => (
          <li key={goal.objective_id} lang="fi">
            {goal.goal}
          </li>
        ))}
      </ul>
    </StartLessons>
  )
}

function Details({ assignment, close }: { assignment: Assignment; close: () => void }) {
  const { t: label } = useTranslation('school-assignments', { lng: 'fi' })
  const [detail, setDetail] = useState<Assignment | null>()
  const [page, setPage] = useState<string>()
  const lastButton = useRef<HTMLButtonElement | null>(null)
  const id = assignment.assignment_id
  useEffect(() => {
    const controller = new AbortController()
    void schoolGet<Assignment>('/me/assignments/' + encodeURIComponent(id), controller.signal)
      .then(result => {
        if (!controller.signal.aborted) setDetail(result.assignment_id === id ? result : null)
      })
      .catch(() => {
        if (!controller.signal.aborted) setDetail(null)
      })
    return () => controller.abort()
  }, [id, assignment])
  const back = (
    <button type="button" className="school-action" onClick={close}>
      <ChevronLeft size={18} aria-hidden />
      {label('back')}
    </button>
  )
  if (detail === undefined) return <p role="status">{label('loading')}</p>
  if (!detail || detail.scope_version !== assignment.scope_version)
    return (
      <div role="alert" className="space-y-3">
        <p>{label('unavailable')}</p>
        {back}
      </div>
    )
  const activePage = page && detail.references.some(ref => ref.page_id === page) ? page : null
  return (
    <div className={activePage ? 'grid gap-4 lg:grid-cols-2' : 'space-y-4'}>
      <article className={'min-w-0 space-y-4 ' + (activePage ? 'hidden lg:block' : '')}>
        {back}
        <div className="school-card">
          <h2 className="break-all text-xl font-semibold">{detail.book_title}</h2>
          <AssignmentGoals assignment={detail} />
          <p>
            {label('target')} · {label('level' + detail.objectives[0].target)}
          </p>
          <AssignmentFacts
            date={detail.deadline}
            english={detail.english}
            overdue={detail.overdue}
            policy={detail.balance}
            balance={detail.balance}
            learner
          />
          <p className="text-sm text-muted-foreground">{label('boundary')}</p>
          <h3 className="font-semibold">{label('source')}</h3>
          <ul className="space-y-2">
            {detail.references.map(ref => (
              <li key={ref.page_id}>
                <button
                  type="button"
                  className="school-action max-w-full break-words text-left"
                  onClick={event => {
                    lastButton.current = event.currentTarget
                    setPage(ref.page_id)
                  }}
                >
                  <BookOpen size={18} className="shrink-0" aria-hidden />
                  <span className="min-w-0">
                    {label('printed', { n: ref.printed })}
                    {ref.sections.length ? ' · ' + ref.sections.join(', ') : ''}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      </article>
      {activePage && (
        <SourceViewer
          assignmentId={id}
          scopeVersion={detail.scope_version}
          pageId={activePage}
          onClose={() => {
            setPage(undefined)
            requestAnimationFrame(() => lastButton.current?.focus({ preventScroll: true }))
          }}
          onUnavailable={() => setDetail(null)}
        />
      )}
    </div>
  )
}

type Props = { assignments: readonly Assignment[]; full?: boolean }

export function TodayAssignments({ assignments, full = false }: Props) {
  const { t: label } = useTranslation('school-assignments', { lng: 'fi' })
  const [filter, setFilter] = useState('all')
  const [selected, setSelected] = useState<string>()
  const active = assignments.find(item => item.assignment_id === selected)
  const visible = assignments.filter(
    item => filter === 'all' || item.overdue === (filter === 'overdue')
  )
  const [actions, setActions] = useState<Record<string, LessonAction>>({})
  const onAction = useCallback((id: string, action: LessonAction) => {
    setActions(previous => (previous[id] === action ? previous : { ...previous, [id]: action }))
  }, [])
  // Prefer returning to unfinished work, then follow the visible due-date order.
  const primary =
    visible.find(item => actions[item.assignment_id] === 'ongoing') ??
    visible.find(item => actions[item.assignment_id] === 'new')
  const buttons = useRef(new Map<string, HTMLButtonElement>())
  function close() {
    setSelected(undefined)
    if (selected)
      requestAnimationFrame(() => buttons.current.get(selected)?.focus({ preventScroll: true }))
  }
  return (
    <section lang="fi" className="space-y-4">
      {active ? (
        <Details
          key={active.assignment_id + '-' + active.scope_version}
          assignment={active}
          close={close}
        />
      ) : (
        <>
          <div className="flex flex-wrap items-end justify-between gap-3">
            {full ? (
              <Link className="school-action" href="/school/today">
                <ChevronLeft size={18} aria-hidden />
                {label('today')}
              </Link>
            ) : (
              <Link className="school-action" href="/school/assignments">
                {label('mine')}
              </Link>
            )}
            {(assignments.length > 1 || filter !== 'all') && (
              <label>
                {label('filter')}
                <select
                  className={field}
                  value={filter}
                  onChange={event => setFilter(event.target.value)}
                >
                  <option value="all">{label('all')}</option>
                  <option value="current">{label('current')}</option>
                  <option value="overdue">{label('overdue')}</option>
                </select>
              </label>
            )}
          </div>
          {selected && !active && <p role="alert">{label('unavailable')}</p>}
          {!visible.length && !selected && <p role="status">{label('none')}</p>}
          {visible.map(assignment => (
            <article
              key={assignment.assignment_id + '-' + assignment.scope_version}
              className="school-card"
            >
              <div className="flex flex-wrap items-center justify-between gap-2 text-sm text-muted-foreground">
                <span>{label('mathematics')}</span>
                <span>
                  {label('deadline')} ·{' '}
                  <time dateTime={assignment.deadline}>{dateLabel(assignment.deadline)}</time>
                  {assignment.overdue ? ' · ' + label('overdue') : ''}
                </span>
              </div>
              <h2 className="break-all text-xl font-semibold">{assignment.book_title}</h2>
              <p>
                {label('pageTab')} {assignment.references.map(ref => ref.printed).join(', ')}
              </p>
              <p className="text-sm">
                {label('target')} · {label('level' + assignment.objectives[0].target)}
              </p>
              <p className="text-sm">
                {label('minutes', { n: assignment.balance.allowance_seconds / 60 })} ·{' '}
                {label(assignment.balance.mode)}
                {assignment.balance.mode === 'limited' &&
                  ' · ' + label('plus', { n: assignment.balance.extension_seconds / 60 })}
              </p>
              <AssignmentGoals
                assignment={assignment}
                highlight={assignment === primary}
                onAction={onAction}
              />
              <button
                type="button"
                className="school-action"
                ref={button => {
                  if (button) buttons.current.set(assignment.assignment_id, button)
                  else buttons.current.delete(assignment.assignment_id)
                }}
                onClick={() => setSelected(assignment.assignment_id)}
              >
                {label('details')}
              </button>
            </article>
          ))}
        </>
      )}
    </section>
  )
}
