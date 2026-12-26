'use client'

import { useTranslation } from 'react-i18next'
import type {
  SchemaAssignmentReference as Reference,
  SchemaTimeBalance as Balance,
  SchemaTimePolicy as Policy,
} from '@/contracts/generated/api'

export function dateLabel(day: string) {
  const [year, month, date] = day.split('-')
  return Number(date) + '.' + Number(month) + '.' + year
}

export function AssignmentFacts({
  date,
  overdue,
  english,
  policy,
  balance,
  learner = false,
}: {
  date: string
  overdue: boolean
  english: boolean
  policy: Policy
  balance?: Balance
  learner?: boolean
}) {
  const { t: label } = useTranslation('school-assignments', { lng: learner ? 'fi' : undefined })
  return (
    <dl className="grid gap-3 text-sm sm:grid-cols-2">
      <div>
        <dt className="font-semibold">{label('deadline')}</dt>
        <dd>
          <time dateTime={date}>{dateLabel(date)}</time>
          {overdue && (
            <>
              {' '}
              · {label('overdue')}. {learner && label('stillOpen')}
            </>
          )}
        </dd>
        <dd>{label(english ? 'languages' : 'finnish')}</dd>
      </div>
      <div>
        <dt className="font-semibold">{label('minutes', { n: policy.allowance_seconds / 60 })}</dt>
        <dd>
          {label(policy.mode + 'Hint')}{' '}
          {policy.mode === 'limited' && label('plus', { n: policy.extension_seconds / 60 })}
        </dd>
        {balance && (
          <dd className="mt-1 font-medium">
            {balance.stopped
              ? label('timeUsed')
              : balance.remaining_seconds === null
                ? label('unlimited')
                : label('remaining', { n: Math.ceil(balance.remaining_seconds / 60) })}
          </dd>
        )}
      </div>
    </dl>
  )
}

export function PrintedReferences({ references }: { references: readonly Reference[] }) {
  const { t: label } = useTranslation('school-assignments')
  return (
    <div className="space-y-2">
      <p className="font-medium">{label('chosenCount', { n: references.length })}</p>
      <ul className="space-y-1 break-words text-sm">
        {references.map(ref => (
          <li key={ref.page_id}>
            {label('printed', { n: ref.printed })}
            {ref.sections.length ? ' · ' + ref.sections.join(', ') : ''}
          </li>
        ))}
      </ul>
    </div>
  )
}
