'use client'

import Link from 'next/link'
import { ArrowRight, Award, BookOpenCheck } from 'lucide-react'
import { useTranslation } from 'react-i18next'

import type { SchemaSchoolReviewQueue } from '@/contracts/generated/api'
import { StartLesson } from '@/features/school-learning/lessons/StartLesson'
import { usePrivateReport } from './usePrivateReport'

export function ProgressLinks() {
  const { t: schoolText } = useTranslation('school-mastery', { lng: 'fi' })
  const { t: rewardText } = useTranslation('school-rewards', { lng: 'fi' })
  return (
    <nav lang="fi" className="flex flex-wrap gap-3 [overflow-wrap:anywhere]">
      <Link
        href="/school/practice"
        className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-border px-4 font-medium hover:bg-muted"
      >
        <BookOpenCheck size={18} aria-hidden />
        {schoolText('practice')}
        <ArrowRight size={16} aria-hidden />
      </Link>
      <Link
        prefetch={false}
        href="/school/achievements"
        className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-border px-4 font-medium hover:bg-muted"
      >
        <Award size={18} aria-hidden />
        {rewardText('heading')}
        <ArrowRight size={16} aria-hidden />
      </Link>
    </nav>
  )
}

export function DueReviews() {
  const { t: schoolText } = useTranslation('school-mastery', { lng: 'fi' })
  const { value, status, retry } = usePrivateReport<SchemaSchoolReviewQueue>('/me/reviews', 30000)
  if (value && !value.recording) return null
  return (
    <section
      lang="fi"
      className="space-y-3 [overflow-wrap:anywhere] rounded-2xl border border-border bg-card p-4 sm:p-5 text-card-foreground"
    >
      <h2 className="text-xl font-semibold">{schoolText('reviewHeading')}</h2>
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
      {status === 'loading' && <p role="status">{schoolText('loading')}</p>}
      {value?.reviews.length === 0 && <p>{schoolText('caughtUp')}</p>}
      {value?.reviews.map(review => (
        <article
          key={`${review.assignment_id}-${review.objective_id}-${review.kind}`}
          className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-3"
        >
          <div className="min-w-0 break-words">
            <h3 className="text-lg font-medium">{review.goal}</h3>
            <p>{schoolText(review.kind)}</p>
          </div>
          {review.blocked ? (
            <p>{schoolText('blocked')}</p>
          ) : (
            <StartLesson
              assignmentId={review.assignment_id}
              objectiveId={review.objective_id}
              kind={review.kind}
              subtle
            />
          )}
        </article>
      ))}
    </section>
  )
}
