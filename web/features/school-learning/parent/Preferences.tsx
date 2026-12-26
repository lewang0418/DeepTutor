'use client'

import { useState, type FormEvent } from 'react'
import { useTranslation } from 'react-i18next'
import { Field } from '@/shared/ui/Field'
import type {
  SchemaDailyPreference,
  SchemaSchoolPreferences,
  SchemaSchoolAuthority,
} from '@/contracts/generated/api'
import { schoolSend } from '../api'
import { Resource } from './Resource'

export function Preferences({
  value,
  path,
  canSetTime,
}: {
  value: SchemaSchoolPreferences
  path: string
  canSetTime: boolean
}) {
  const { t: label } = useTranslation('school-family')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [state, setState] = useState<string>()
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const data = new FormData(form)
    const age = Number(data.get('age'))
    const objective = String(data.get('objective')).trim()
    const minutes = canSetTime
      ? data.get('minutes')
        ? Number(data.get('minutes'))
        : null
      : value.daily_minutes
    const issues: Record<string, string> = {}
    if (!Number.isInteger(age) || age < 6 || age > 15) issues.age = label('ageError')
    if (!objective || objective.length > 160) issues.objective = label('objectiveError')
    if (minutes !== null && (!Number.isInteger(minutes) || minutes < 1 || minutes > 240))
      issues.minutes = label('minutesError')
    setErrors(issues)
    setState(undefined)
    const first = Object.keys(issues)[0]
    if (first) {
      form.querySelector<HTMLInputElement>('[name=' + first + ']')?.focus()
      return
    }
    const body: SchemaSchoolPreferences = {
      ...value,
      age,
      objective,
      daily_minutes: minutes,
      english: data.has('english'),
      diagram: data.has('diagram'),
    }
    setState('saving')
    try {
      await schoolSend(path + '/preferences', 'PUT', body)
      setState('saved')
    } catch {
      setState('error')
    }
  }
  return (
    <form className="school-card" noValidate onChange={() => setState(undefined)} onSubmit={save}>
      <h2 className="text-xl font-semibold">{label('profile')}</h2>
      <p>{label('learning')}</p>
      <p className="text-sm text-muted-foreground">{label('learningHint')}</p>
      <fieldset disabled={state === 'saving'} className="grid items-end gap-4 sm:grid-cols-2">
        <Field label={label('age')} error={errors.age}>
          <input
            className="school-field"
            type="number"
            name="age"
            required
            min={6}
            max={15}
            defaultValue={value.age}
          />
        </Field>
        {canSetTime && (
          <Field label={label('minutes')} error={errors.minutes}>
            <input
              className="school-field"
              type="number"
              name="minutes"
              min={1}
              max={240}
              defaultValue={value.daily_minutes ?? ''}
            />
          </Field>
        )}
        <Field label={label('objective')} className="sm:col-span-2" error={errors.objective}>
          <input
            name="objective"
            className="school-field"
            defaultValue={value.objective}
            required
            maxLength={160}
          />
        </Field>
        <label className="school-option">
          <input name="english" type="checkbox" defaultChecked={value.english} />
          {label('english')}
        </label>
        <label className="school-option">
          <input name="diagram" type="checkbox" defaultChecked={value.diagram} />
          {label('diagram')}
        </label>
      </fieldset>
      {Object.keys(errors).length > 0 && (
        <p role="alert" className="sr-only">
          {Object.values(errors).join(' ')}
        </p>
      )}
      <div className="flex flex-wrap items-center gap-3">
        <button type="submit" className="school-primary" disabled={state === 'saving'}>
          {label('save')}
        </button>
        <p role={state === 'error' ? 'alert' : 'status'}>{state && label(state)}</p>
      </div>
    </form>
  )
}

export function Proposal({ path, refresh }: { path: string; refresh: () => void }) {
  const { t: label } = useTranslation('school-family')
  const [error, setError] = useState(false)
  async function decide(enabled: boolean) {
    try {
      await schoolSend(path + '/diagram', 'PUT', { enabled })
      refresh()
    } catch {
      setError(true)
    }
  }
  return (
    <Resource<SchemaSchoolAuthority> path={path + '/diagram'}>
      {data =>
        data.enabled ? (
          <section className="school-card">
            <h2 className="font-semibold">{label('proposal')}</h2>
            <div className="flex flex-wrap gap-2">
              <button type="button" className="school-primary" onClick={() => void decide(true)}>
                {label('yes')}
              </button>
              <button type="button" className="school-action" onClick={() => void decide(false)}>
                {label('no')}
              </button>
            </div>
            {error && <p role="alert">{label('error')}</p>}
          </section>
        ) : null
      }
    </Resource>
  )
}

export function DailyTime({ path }: { path: string }) {
  const { t: label } = useTranslation('school-family')
  const [state, setState] = useState<string>()
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const raw = new FormData(form).get('minutes')
    const daily_minutes = raw ? Number(raw) : null
    if (
      daily_minutes !== null &&
      (!Number.isInteger(daily_minutes) || daily_minutes < 1 || daily_minutes > 240)
    ) {
      setState('minutesError')
      form.querySelector('input')?.focus()
      return
    }
    setState('saving')
    try {
      await schoolSend(path + '/daily', 'PUT', { daily_minutes })
      setState('saved')
    } catch {
      setState('error')
    }
  }
  return (
    <Resource<SchemaDailyPreference> path={path + '/daily'}>
      {value => (
        <form
          className="school-card"
          onSubmit={save}
          onChange={() => setState(undefined)}
          noValidate
        >
          <Field
            label={label('minutes')}
            error={state === 'minutesError' ? label('minutesError') : undefined}
          >
            <input
              type="number"
              name="minutes"
              min={1}
              max={240}
              className="school-field"
              defaultValue={value.daily_minutes ?? ''}
            />
          </Field>
          <button type="submit" className="school-primary" disabled={state === 'saving'}>
            {label('save')}
          </button>
          {state && (
            <p role={state === 'error' || state === 'minutesError' ? 'alert' : 'status'}>
              {label(state)}
            </p>
          )}
        </form>
      )}
    </Resource>
  )
}
