'use client'

import { CircleCheck } from 'lucide-react'
import { useTranslation } from 'react-i18next'

/** Only the server's original acknowledgement carries these transient events. */
export function Recognition({
  events,
  objective,
}: {
  events: readonly string[]
  objective: string
}) {
  const { t: label } = useTranslation('school-rewards', { lng: 'fi' })
  const messages = Array.from(new Set(events))
    .map(event => {
      if (event === 'improvement')
        return (
          <p key={event}>
            <strong>{label('gain')}</strong> {label('improvementReason')}
          </p>
        )
      if (event === 'correction')
        return (
          <div key={event} className="space-y-1">
            <strong>{label('correction')}</strong>
            <p>{objective}</p>
            <p>{label('correctionReason')}</p>
          </div>
        )
      const match = /^recall:([1-9]\d{0,3})$/.exec(event)
      const days = Number(match?.[1])
      if (days >= 2 && days <= 3650) return <p key={event}>{label('recall', { days })}</p>
      return null
    })
    .filter(Boolean)
  if (!messages.length) return null
  return (
    <div
      lang="fi"
      role="status"
      aria-atomic="true"
      className="flex items-start gap-3 rounded-xl border border-border bg-card p-4 text-card-foreground [overflow-wrap:anywhere]"
    >
      <CircleCheck size={22} aria-hidden className="mt-0.5 shrink-0 text-primary" />
      <div className="space-y-2">{messages}</div>
    </div>
  )
}
