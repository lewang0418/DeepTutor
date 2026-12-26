'use client'

import Link from 'next/link'
import { ChevronLeft } from 'lucide-react'
import { useTranslation } from 'react-i18next'

import type { SchemaSchoolProgress } from '@/contracts/generated/api'
import { StartLesson } from '@/features/school-learning/lessons/StartLesson'
import { AssignmentMetrics, MasteryIndicator } from './MasteryIndicator'
import { usePrivateReport } from './usePrivateReport'

export function Practice() {
  const { t: schoolText } = useTranslation('school-mastery', { lng: 'fi' })
  const { value, status, retry } = usePrivateReport<SchemaSchoolProgress>('/me/progress', 10000)
  const available = value?.recording
    ? value.assignments.flatMap(assignment => (assignment.blocked ? [] : assignment.objectives))
    : []
  const primary =
    available.find(goal => goal.mastery.due.length > 0) ??
    available.find(goal => goal.needs_practice) ??
    available[0]
  return (
    <div lang="fi" className="mx-auto max-w-3xl [overflow-wrap:anywhere] space-y-5 p-4 md:p-8">
      <Link className="inline-flex min-h-11 items-center gap-1 underline" href="/school/today">
        <ChevronLeft size={18} aria-hidden />
        {schoolText('today')}
      </Link>
      <h1 className="text-3xl font-semibold">{schoolText('practice')}</h1>
      {status === 'loading' && <p role="status">{schoolText('loading')}</p>}
      {status === 'failed' && (
        <div role="alert">
          <p>{schoolText('unavailable')}</p>
          <button
            type="button"
            className="min-h-11 rounded-xl border border-border px-4"
            onClick={retry}
          >
            {schoolText('retry')}
          </button>
        </div>
      )}
      {value && !value.recording && <p>{schoolText('recordingOff')}</p>}
      {value?.recording && value.assignments.length === 0 && <p>{schoolText('noAssignments')}</p>}
      {value?.recording &&
        value.assignments.map(assignment => (
          <section key={assignment.assignment_id} className="space-y-3">
            <h2 className="break-words text-2xl font-semibold">{assignment.title}</h2>
            <AssignmentMetrics assignment={assignment} learner />
            {assignment.blocked && <p>{schoolText('blocked')}</p>}
            {assignment.objectives.map(goal => (
              <article
                key={goal.objective_id}
                className="space-y-3 [overflow-wrap:anywhere] rounded-2xl border border-border bg-card p-4 sm:p-5 text-card-foreground"
              >
                <MasteryIndicator
                  objective={goal}
                  learner
                  action={
                    !assignment.blocked &&
                    [...goal.mastery.due, 'practice' as const].map((kind, index) => (
                      <div
                        key={kind}
                        className="mt-3 flex flex-wrap items-center justify-between gap-2"
                      >
                        <h4 className="font-medium">
                          {schoolText(kind === 'practice' ? 'practiceMore' : kind)}
                        </h4>
                        <StartLesson
                          assignmentId={assignment.assignment_id}
                          objectiveId={goal.objective_id}
                          kind={kind}
                          subtle={goal !== primary || index > 0}
                        />
                      </div>
                    ))
                  }
                />
              </article>
            ))}
          </section>
        ))}
    </div>
  )
}
