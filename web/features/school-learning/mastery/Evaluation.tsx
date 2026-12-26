'use client'

import Link from 'next/link'
import { useTranslation } from 'react-i18next'
import { dateLabel } from '../assignments/AssignmentFacts'

import type { SchemaSchoolEvaluation } from '@/contracts/generated/api'
import { usePrivateReport } from './usePrivateReport'

export function Evaluation({ studentId }: { studentId: string }) {
  const path = /^[A-Za-z0-9_-]{1,128}$/.test(studentId) ? `/students/${studentId}/evaluation` : null
  const { t: schoolText } = useTranslation('school-mastery')
  const { value, status, edit, retry } = usePrivateReport<SchemaSchoolEvaluation>(path, 10000)
  const saving = status === 'saving'
  const control =
    'min-h-11 rounded-xl border border-border px-4 py-2 hover:bg-muted focus-visible:outline-2'
  return (
    <div className="mx-auto max-w-3xl [overflow-wrap:anywhere] space-y-5 p-4 md:p-8">
      <Link href="/school/parent" className="inline-flex min-h-11 items-center underline">
        {schoolText('overview')}
      </Link>
      <h1 className="text-2xl font-semibold">{schoolText('assessment')}</h1>
      {status === 'failed' && (
        <div role="alert">
          <p>{schoolText('unavailable')}</p>
          {path && (
            <button className={control} onClick={retry}>
              {schoolText('retry')}
            </button>
          )}
        </div>
      )}
      {status === 'loading' && <p role="status">{schoolText('loading')}</p>}
      {path && value && (
        <>
          <p>{schoolText('instructions')}</p>
          <p className="text-sm text-muted-foreground">{schoolText('privacy')}</p>
          {value.assignments.length === 0 && <p>{schoolText('noAssignments')}</p>}
          {value.assignments.map(assignment => (
            <section
              key={assignment.assignment_id}
              className="space-y-2 rounded-2xl border border-border bg-card p-4"
            >
              <h2 className="font-semibold">{assignment.book}</h2>
              <p className="text-sm text-muted-foreground">
                {schoolText('deadline')} ·{' '}
                <time dateTime={assignment.deadline}>{dateLabel(assignment.deadline)}</time>
              </p>
              <p lang="fi">{assignment.objectives.join(' · ')}</p>
              <button
                type="button"
                className={control}
                disabled={saving}
                onClick={() =>
                  edit(`${path}/assignments/${encodeURIComponent(assignment.assignment_id)}`, {
                    enabled: !assignment.pending,
                  })
                }
              >
                {schoolText(assignment.pending ? 'cancelObservation' : 'observe')}
              </button>
            </section>
          ))}
          <h2 className="text-xl font-semibold">{schoolText('responses')}</h2>
          {saving && <p role="status">{schoolText('saving')}</p>}
          {value.responses.length === 0 && <p>{schoolText('noResponses')}</p>}
          {value.responses.map(row => (
            <section
              key={row.attempt_id}
              className="space-y-2 rounded-2xl border border-border bg-card p-4"
            >
              <h3 lang="fi" className="font-medium">
                {row.label}
              </h3>
              <p>
                {schoolText('reference')} <code className="break-all">{row.attempt_id}</code>
              </p>
              <fieldset disabled={saving}>
                <legend>{schoolText('question')}</legend>
                {row.teaching ? (
                  <p role="status" className="mt-2 font-semibold">
                    {schoolText(row.teaching)}
                  </p>
                ) : (
                  <div className="mt-3 flex flex-wrap gap-3">
                    {(['yes', 'no', 'unsure'] as const).map(flag => (
                      <button
                        key={flag}
                        type="button"
                        className={control}
                        onClick={() => edit(path, { attempt_id: row.attempt_id, teaching: flag })}
                      >
                        {schoolText(flag)}
                      </button>
                    ))}
                  </div>
                )}
              </fieldset>
            </section>
          ))}
        </>
      )}
    </div>
  )
}
