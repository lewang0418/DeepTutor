'use client'

import Link from 'next/link'
import { useEffect, useRef } from 'react'
import { useTranslation } from 'react-i18next'

import { RecommendationCard, ReportStatus, useReport } from './Report'

export function Recommendations({ studentId }: { studentId: string }) {
  const { t: label } = useTranslation('school-insights')
  const state = useReport(studentId)
  const { report } = state
  const visited = useRef('')
  useEffect(() => {
    // The target may arrive after Next has already followed the fragment.
    if (!report || !window.location.hash) return
    const id = window.location.hash.slice(1)
    if (
      visited.current === id ||
      !report.observations.some(item => 'activity-' + encodeURIComponent(item.objective_id) === id)
    )
      return
    document.getElementById(id)?.focus()
    visited.current = id
  }, [report])
  return (
    <div className="mx-auto max-w-3xl space-y-5 p-4 md:p-8 [overflow-wrap:anywhere]">
      <Link
        href="/school/parent"
        prefetch={false}
        className="inline-flex min-h-11 items-center underline"
      >
        {label('overview')}
      </Link>
      <h1 className="text-3xl font-semibold">{label('recommendations')}</h1>
      <ReportStatus state={state} />
      {report && (
        <>
          <h2 className="text-xl font-semibold">{report.name}</h2>
          {!report.progress.recording ? (
            <p>{label('off')}</p>
          ) : report.observations.length === 0 ? (
            <p>{label('noPattern')}</p>
          ) : (
            report.observations.map(item => (
              <RecommendationCard key={item.objective_id} report={report} item={item} expanded />
            ))
          )}
        </>
      )}
    </div>
  )
}
