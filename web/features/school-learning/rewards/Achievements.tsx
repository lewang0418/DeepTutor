'use client'

import Link from 'next/link'
import { Award, ChevronLeft, Lightbulb } from 'lucide-react'
import { useTranslation } from 'react-i18next'

import type { SchemaSchoolAchievement, SchemaSchoolAchievements } from '@/contracts/generated/api'
import { usePrivateReport } from '../mastery/usePrivateReport'

function useAchievements() {
  const report = usePrivateReport<SchemaSchoolAchievements>('/me/achievements', 10000)
  const { value } = report
  if (!value && report.status !== 'ready') return report
  // An incomplete optional response must not interrupt the lesson summary.
  if (
    !value ||
    typeof value.recording !== 'boolean' ||
    !Number.isSafeInteger(value.total_xp) ||
    !Array.isArray(value.awards) ||
    !value.awards.every(
      award =>
        typeof award?.objective_id === 'string' &&
        typeof award.goal === 'string' &&
        (award.kind === 'improvement' || award.kind === 'correction') &&
        Number.isSafeInteger(award.xp) &&
        typeof award.earned_at === 'string' &&
        Number.isFinite(Date.parse(award.earned_at))
    )
  )
    return { ...report, status: 'failed' as const, value: undefined }
  return report
}

function AwardCard({
  award,
  compact = false,
}: {
  award: SchemaSchoolAchievement
  compact?: boolean
}) {
  const { t: label } = useTranslation('school-rewards', { lng: 'fi' })
  const improvement = award.kind === 'improvement'
  const Icon = improvement ? Lightbulb : Award
  const Heading = compact ? 'h3' : 'h2'
  return (
    <article className="flex min-w-0 items-start gap-3 rounded-2xl border border-border bg-card p-4 text-card-foreground [overflow-wrap:anywhere] sm:p-5">
      <span aria-hidden className="grid size-11 shrink-0 place-items-center rounded-xl bg-muted">
        <Icon size={24} />
      </span>
      <div className="min-w-0 flex-1 space-y-2">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <Heading className="text-xl font-semibold">{label(award.kind)}</Heading>
          {improvement && (
            <span className="font-semibold tabular-nums">
              {label('points', { points: award.xp })}
            </span>
          )}
        </div>
        <p className="font-medium">{award.goal}</p>
        <p>{label(improvement ? 'improvementReason' : 'correctionReason')}</p>
        {!compact && (
          <time className="block text-sm text-muted-foreground" dateTime={award.earned_at}>
            {new Intl.DateTimeFormat('fi-FI', { dateStyle: 'long' }).format(
              new Date(award.earned_at)
            )}
          </time>
        )}
      </div>
    </article>
  )
}

export function Achievements() {
  const { t: label } = useTranslation('school-rewards', { lng: 'fi' })
  const { value, status, retry } = useAchievements()
  return (
    <div lang="fi" className="mx-auto max-w-3xl space-y-4 p-4 [overflow-wrap:anywhere] md:p-8">
      <Link
        prefetch={false}
        href="/school/today"
        className="inline-flex min-h-11 items-center gap-1 underline"
      >
        <ChevronLeft size={18} aria-hidden />
        {label('today')}
      </Link>
      <h1 className="text-3xl font-semibold">{label('heading')}</h1>
      {status === 'loading' && <p role="status">{label('loading')}</p>}
      {status === 'failed' && (
        <div role="alert" className="space-y-3">
          <p>{label('unavailable')}</p>
          <button type="button" className="school-action" onClick={retry}>
            {label('retry')}
          </button>
        </div>
      )}
      {value && !value.recording && <p>{label('off')}</p>}
      {value?.recording && (
        <>
          <dl className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-muted px-5 py-3">
            <dt>{label('total')}</dt>
            <dd className="text-xl font-semibold tabular-nums">
              {label('points', { points: value.total_xp })}
            </dd>
          </dl>
          {value.awards.length === 0 && <p>{label('empty')}</p>}
          {value.awards.map(award => (
            <AwardCard key={award.objective_id + '-' + award.kind} award={award} />
          ))}
        </>
      )}
    </div>
  )
}

/** Reopening a summary shows previously confirmed awards without announcing them again. */
export function AwardSummary({ objectiveId }: { objectiveId: string }) {
  const { t: label } = useTranslation('school-rewards', { lng: 'fi' })
  const { value } = useAchievements()
  const awards = value?.awards.filter(award => award.objective_id === objectiveId)
  if (!value?.recording || !awards?.length) return null
  return (
    <section lang="fi" className="space-y-3 [overflow-wrap:anywhere]">
      <h2 className="text-xl font-semibold">{label('onGoal')}</h2>
      {awards.map(award => (
        <AwardCard key={award.kind} award={award} compact />
      ))}
    </section>
  )
}
