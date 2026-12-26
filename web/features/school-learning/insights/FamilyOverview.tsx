'use client'

import Link from 'next/link'
import { useId } from 'react'
import { useTranslation } from 'react-i18next'

import type { SchemaSchoolChild, SchemaSchoolInsights } from '@/contracts/generated/api'
import { AssignmentMetrics, MasteryIndicator } from '../mastery/MasteryIndicator'
import { RecommendationCard, ReportStatus, useReport } from './Report'

function ChildProgress({ report, stale }: { report: SchemaSchoolInsights; stale: boolean }) {
  const { t: label, i18n } = useTranslation('school-insights')
  const student = encodeURIComponent(report.student_id)
  const date = new Intl.DateTimeFormat(i18n.resolvedLanguage, {
    dateStyle: 'medium',
    timeStyle: 'short',
  })
  const { progress } = report
  if (!progress.recording) return <p>{label('off')}</p>
  const assignments = [...progress.assignments].sort((a, b) =>
    (b.last_activity ?? '').localeCompare(a.last_activity ?? '')
  )
  return (
    <>
      {!assignments.some(item => item.last_activity) && <p>{label('noActivity')}</p>}
      {assignments.map(assignment => (
        <section key={assignment.assignment_id} className="space-y-3 border-t border-border pt-3">
          <h4 lang="fi" className="text-lg font-medium">
            {assignment.title}
          </h4>
          {assignment.last_activity && (
            <p className="text-sm text-muted-foreground">
              {label('latest')} ·{' '}
              <time dateTime={assignment.last_activity}>
                {date.format(new Date(assignment.last_activity))}
              </time>
            </p>
          )}
          <div data-school-result={!stale && assignment.assessed > 0 ? 'confirmed' : undefined}>
            <AssignmentMetrics assignment={assignment} learner={false} />
          </div>
          {!stale && (
            <>
              {report.observations
                .filter(item => item.assignment_id === assignment.assignment_id)
                .map(item => (
                  <RecommendationCard key={item.objective_id} item={item} report={report} />
                ))}
              <details>
                <summary className="cursor-pointer font-medium underline underline-offset-4">
                  {label('inspect')}
                </summary>
                {assignment.objectives.map(objective => (
                  <div
                    key={objective.objective_id}
                    className="space-y-2 border-t border-border py-3"
                  >
                    <MasteryIndicator objective={objective} learner={false} />
                    {report.can_edit && (
                      <div className="flex flex-wrap gap-2">
                        {report.sources
                          .filter(source => source.objective_id === objective.objective_id)
                          .map(source => (
                            <Link
                              prefetch={false}
                              key={source.page_id}
                              className="school-action"
                              href={`/school/parent/textbooks?student=${student}&book=${encodeURIComponent(source.book_id)}&page=${encodeURIComponent(source.page_id)}&revision=${source.revision}`}
                            >
                              {label('original', { page: source.printed })}
                            </Link>
                          ))}
                      </div>
                    )}
                  </div>
                ))}
              </details>
            </>
          )}
        </section>
      ))}
      {!stale && (
        <div className="flex flex-wrap gap-2">
          {report.observations.length === 0 && (
            <Link
              prefetch={false}
              className="school-action"
              href={`/school/parent/recommendations?student=${student}`}
            >
              {label('recommendations')}
            </Link>
          )}
          {report.can_observe && assignments.length > 0 && (
            <Link
              prefetch={false}
              className="school-action"
              href={`/school/parent/evaluation?student=${student}`}
            >
              {label('observe')}
            </Link>
          )}
        </div>
      )}
    </>
  )
}

function ChildCard({ student }: { student: SchemaSchoolChild }) {
  const name = useId()
  const state = useReport(student.student_id, true)
  if (state.denied) return null
  return (
    <article
      data-school-report=""
      aria-labelledby={name}
      className="school-card min-w-0 [overflow-wrap:anywhere]"
    >
      <div className="flex items-center justify-between gap-2">
        <h3 id={name} data-school-child="" className="text-xl font-semibold">
          {state.report?.name ?? student.name}
        </h3>
        {state.report && state.status === 'refreshing' && <ReportStatus state={state} />}
      </div>
      {(!state.report || state.status !== 'refreshing') && <ReportStatus state={state} />}
      {state.report && <ChildProgress report={state.report} stale={state.stale} />}
    </article>
  )
}

export function FamilyOverview({ students }: { students: readonly SchemaSchoolChild[] }) {
  const { t: label } = useTranslation('school-insights')
  const reports = students.filter(student => student.permissions.includes('view_reports'))
  if (!reports.length) return null
  return (
    <section className="space-y-3">
      <h2 className="text-xl font-semibold">{label('progress')}</h2>
      <div className="grid items-start gap-3 md:grid-cols-2">
        {reports.map(student => (
          <ChildCard key={student.student_id} student={student} />
        ))}
      </div>
    </section>
  )
}
