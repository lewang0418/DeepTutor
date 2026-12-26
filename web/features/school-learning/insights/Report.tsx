'use client'

import Link from 'next/link'
import { useTranslation } from 'react-i18next'

import type { SchemaSchoolInsights, SchemaSchoolObservation } from '@/contracts/generated/api'
import { usePrivateReport } from '../mastery/usePrivateReport'

export function useReport(studentId: string, keepSummary = false) {
  const path = /^[A-Za-z0-9_-]{1,128}$/.test(studentId) ? `/students/${studentId}/insights` : null
  const { value, status, retry, stale, denied } = usePrivateReport<SchemaSchoolInsights>(
    path,
    5000,
    keepSummary
  )
  const report = value?.student_id === studentId ? value : undefined
  return { report, retry, stale, denied, status: value && !report ? 'failed' : status }
}

export function ReportStatus({ state }: { state: ReturnType<typeof useReport> }) {
  const { t: label } = useTranslation('school-insights')
  if (state.status === 'failed')
    return (
      <div role="alert" className="space-y-2">
        <p>{label(state.stale ? 'interrupted' : 'failed')}</p>
        {!state.denied && (
          <button type="button" className="school-action" onClick={state.retry}>
            {label('retry')}
          </button>
        )}
      </div>
    )
  if (!state.report) return <p role="status">{label('loading')}</p>
  if (state.status === 'refreshing')
    return <span className="text-sm text-muted-foreground">{label('updating')}</span>
  return null
}

export function RecommendationCard({
  item,
  report,
  expanded = false,
}: {
  item: SchemaSchoolObservation
  report: SchemaSchoolInsights
  expanded?: boolean
}) {
  const { t: label, i18n } = useTranslation('school-insights')
  const student = encodeURIComponent(report.student_id)
  const assignment = encodeURIComponent(item.assignment_id)
  const GoalHeading = expanded ? 'h3' : 'h5'
  const ActivityHeading = expanded ? 'h4' : 'h6'
  const dates = new Intl.DateTimeFormat(i18n.resolvedLanguage, {
    dateStyle: 'medium',
    timeStyle: 'short',
  })
  const anchor = 'activity-' + encodeURIComponent(item.objective_id)
  return (
    <section
      id={expanded ? anchor : undefined}
      tabIndex={expanded ? -1 : undefined}
      className="space-y-2 rounded-xl bg-muted p-4"
    >
      <GoalHeading lang="fi" className="font-semibold">
        {item.goal}
      </GoalHeading>
      <p>{label('pattern', { count: item.occurrences.length })}</p>
      {item.corrected_at && (
        <p className="font-medium">
          {label('corrected', { when: dates.format(new Date(item.corrected_at)) })}
        </p>
      )}
      <ActivityHeading className="pt-1 font-semibold">{label('foldTitle')}</ActivityHeading>
      {!expanded ? (
        <Link
          prefetch={false}
          className="inline-flex min-h-11 items-center gap-2 font-medium underline"
          href={`/school/parent/recommendations?student=${student}#${anchor}`}
        >
          {label('seeActivity')}
        </Link>
      ) : (
        <>
          <p>{label('fold')}</p>
          <details className="rounded-xl bg-card px-4">
            <summary className="cursor-pointer font-medium">{label('practise')}</summary>
            <ol className="list-decimal space-y-2 pb-4 pl-4">
              <li>{label('ask')}</li>
              <li>{label('explain')}</li>
            </ol>
          </details>
          <details>
            <summary className="cursor-pointer font-medium underline">{label('dates')}</summary>
            <ul className="space-y-1">
              {item.occurrences.map((when, index) => (
                <li key={index}>
                  <time dateTime={when}>{dates.format(new Date(when))}</time>
                </li>
              ))}
            </ul>
          </details>
          <div className="flex flex-wrap gap-3">
            {report.can_edit && (
              <Link
                prefetch={false}
                className="school-action"
                href={`/school/parent/assignments?student=${student}&assignment=${assignment}`}
              >
                {label('adjust')}
              </Link>
            )}
            <Link prefetch={false} className="school-action" href="/school/parent">
              {label('monitor')}
            </Link>
          </div>
        </>
      )}
    </section>
  )
}
