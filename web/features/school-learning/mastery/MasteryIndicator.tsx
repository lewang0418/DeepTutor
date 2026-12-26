'use client'

import type { ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { dateLabel } from '../assignments/AssignmentFacts'

import type {
  SchemaSchoolAssignmentProgress,
  SchemaSchoolAttemptResult,
  SchemaSchoolObjectiveProgress,
  SchemaSchoolRecallCheck,
} from '@/contracts/generated/api'

function outcome(result: SchemaSchoolAttemptResult) {
  return result.correct === null ? 'unclear' : result.correct ? 'correct' : 'incorrect'
}

function Metric({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex flex-wrap items-baseline justify-between gap-1 border-b border-border py-2">
      <dt>{label}</dt>
      <dd className="font-medium tabular-nums">{children}</dd>
    </div>
  )
}

export function AssignmentMetrics({
  assignment,
  learner,
}: {
  assignment: SchemaSchoolAssignmentProgress
  learner: boolean
}) {
  const { t: schoolText } = useTranslation('school-mastery', learner ? { lng: 'fi' } : undefined)
  return (
    <>
      <p className="text-sm text-muted-foreground">
        {schoolText('deadline')} ·{' '}
        <time dateTime={assignment.deadline}>{dateLabel(assignment.deadline)}</time>
      </p>
      <dl className="grid gap-x-6 sm:grid-cols-2">
        <Metric label={schoolText('completed')}>
          {assignment.completed} / {assignment.total}
        </Metric>
        <Metric label={schoolText('coverage')}>
          {assignment.assessed} / {assignment.objectives.length}
        </Metric>
      </dl>
      {assignment.untested.length > 0 && (
        <p>
          {schoolText('uncovered')} · <span lang="fi">{assignment.untested.join(', ')}</span>
        </p>
      )}
      {assignment.target_met && <p className="font-medium">{schoolText('goalMet')}</p>}
    </>
  )
}

export function MasteryIndicator({
  objective,
  learner,
  action,
}: {
  action?: ReactNode
  objective: SchemaSchoolObjectiveProgress
  learner: boolean
}) {
  const { t: schoolText, i18n } = useTranslation(
    'school-mastery',
    learner ? { lng: 'fi' } : undefined
  )
  const GoalHeading = learner ? 'h3' : 'h5'
  const HistoryHeading = learner ? 'h4' : 'h6'
  const { mastery } = objective
  const { level, latest } = mastery
  const locale = learner ? 'fi-FI' : i18n.resolvedLanguage
  const formatter = new Intl.DateTimeFormat(locale, { dateStyle: 'medium', timeStyle: 'short' })
  function retention(check: SchemaSchoolRecallCheck, kind: 'early' | 'delayed') {
    return (
      <>
        {schoolText(check.state)}
        {check.count > 0 && (
          <>
            {' '}
            · {check.hits} / {check.count}
          </>
        )}
        {check.delay_seconds !== null && (
          <>
            {' '}
            ·{' '}
            {schoolText('delay', {
              days: Math.floor(check.delay_seconds / 86400),
              hours: Math.floor(check.delay_seconds / 3600) % 24,
            })}
          </>
        )}
        {check.state === 'untested' && check.due_at && (
          <>
            {' '}
            ·{' '}
            {mastery.due.includes(kind)
              ? schoolText('due')
              : schoolText('readyOn', { when: formatter.format(new Date(check.due_at)) })}
          </>
        )}
      </>
    )
  }
  return (
    <div className="min-w-0 [overflow-wrap:anywhere] space-y-3">
      <GoalHeading lang="fi" className="break-words text-xl font-semibold">
        {objective.goal}
      </GoalHeading>
      <div className="flex gap-1.5" aria-hidden>
        {[1, 2, 3, 4, 5].map(step => (
          <span
            key={step}
            className={`flex-1 rounded-lg border py-1 text-center text-sm font-semibold ${step <= level ? 'border-primary bg-primary text-primary-foreground' : 'border-border bg-muted text-muted-foreground'}`}
          >
            {step}
          </span>
        ))}
      </div>
      <dl className="grid gap-x-5 gap-y-2 sm:grid-cols-2">
        <div>
          <dt>{schoolText('demonstrated')}</dt>
          <dd className="text-lg font-semibold">
            {level
              ? schoolText(`level${level}`)
              : schoolText(mastery.attempted ? 'insufficient' : 'untested')}
          </dd>
        </div>
        <div>
          <dt>{schoolText('target')}</dt>
          <dd className="text-lg font-semibold">{schoolText(`level${objective.target}`)}</dd>
        </div>
        {latest && (
          <div className="sm:col-span-2">
            <dt>{schoolText('latest')}</dt>
            <dd className="font-medium">
              {schoolText(outcome(latest))} · {schoolText(latest.support)}
            </dd>
          </div>
        )}
      </dl>
      {learner && level > 0 && latest?.correct === false && <p>{schoolText('recentDifficulty')}</p>}
      <div className="rounded-xl bg-muted p-3">
        <p className="font-medium">{schoolText('next')}</p>
        <p>
          {level === 5 && objective.needs_practice
            ? schoolText('reviewAction')
            : schoolText(`next${level}`)}
        </p>
        {action}
      </div>
      {latest && (
        <details>
          <summary className="min-h-11 cursor-pointer py-2 font-medium underline underline-offset-4">
            {schoolText('evidence')}
          </summary>
          <dl>
            <Metric label={schoolText('accuracy')}>
              {mastery.correct} / {mastery.attempted}
            </Metric>
            <Metric label={schoolText('remembered')}>{mastery.recalls}</Metric>
            <Metric label={schoolText('explained')}>{mastery.reasoned_successes}</Metric>
            <Metric label={schoolText('transfers')}>
              {mastery.transfers} / {mastery.transfer_attempts} · {schoolText('withReasoning')}{' '}
              {mastery.reasoned_transfers}
            </Metric>
            <Metric label={schoolText('withoutHelp')}>{mastery.independent_successes}</Metric>
            <Metric label={schoolText('withHelp')}>{mastery.assisted}</Metric>
            {mastery.unresolved > 0 && (
              <Metric label={schoolText('awaiting')}>{mastery.unresolved}</Metric>
            )}
            <Metric label={schoolText('early')}>{retention(mastery.early, 'early')}</Metric>
            <Metric label={schoolText('teach_back')}>
              {schoolText(
                mastery.teach_back ? 'met' : mastery.teach_back_attempted ? 'review' : 'untested'
              )}
            </Metric>
            <Metric label={schoolText('delayed')}>{retention(mastery.delayed, 'delayed')}</Metric>
            <Metric label={schoolText('daySeven')}>
              {mastery.day_seven_hits === null ? (
                schoolText('untested')
              ) : (
                <>{mastery.day_seven_hits} / 5</>
              )}
            </Metric>
            <Metric label={schoolText('window')}>
              {mastery.familiar_hits} / {mastery.familiar_count}
            </Metric>
            <Metric label={schoolText('fixes')}>{mastery.corrections}</Metric>
          </dl>
          <HistoryHeading className="mt-4 font-medium">{schoolText('history')}</HistoryHeading>
          <ol className="divide-y divide-border">
            {[...mastery.results].reverse().map((entry, index) => (
              <li className="py-2" key={`${entry.assessed_at}-${index}`}>
                <time className="text-sm text-muted-foreground" dateTime={entry.assessed_at}>
                  {formatter.format(new Date(entry.assessed_at))}
                </time>
                <p>
                  {schoolText(entry.kind)} · {schoolText(outcome(entry))} ·{' '}
                  {schoolText(entry.support)}
                </p>
                {entry.repeated && <p>{schoolText('repeated')}</p>}
                {entry.translated && <p>{schoolText('translated')}</p>}
                {entry.reasoning !== null && (
                  <p>{schoolText(entry.reasoning ? 'reasoningMet' : 'reasoningMissing')}</p>
                )}
              </li>
            ))}
          </ol>
        </details>
      )}
    </div>
  )
}
