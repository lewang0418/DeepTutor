'use client'

import { useState, type FormEvent } from 'react'
import { useTranslation } from 'react-i18next'
import type { SchemaSchoolData } from '@/contracts/generated/api'
import { Dialog } from '@/shared/ui/Dialog'
import { Field } from '@/shared/ui/Field'
import { schoolSend } from '../api'
import { Resource } from './Resource'

interface DataProps {
  path: string
  name: string
  refresh: () => void
}

export function StudentData({
  path,
  collectionVersion,
  ...props
}: DataProps & { collectionVersion: number }) {
  const { t: label } = useTranslation('school-family')
  const [open, setOpen] = useState(false)
  // Refresh erased records without losing a parent's unfinished age correction.
  const [age, setAge] = useState<string>()
  return (
    <Resource<SchemaSchoolData> key={collectionVersion} path={path + '/data'}>
      {data => (
        <>
          {data.pending && <p role="status">{label('pendingRemoval')}</p>}
          {data.previous && !data.pending && (
            <p role="status" className="text-sm">
              {label('localRemoval', { when: new Date(data.previous).toLocaleString() })}{' '}
              {label('providerRemoval')}
            </p>
          )}
          <details
            open={open}
            className="school-card"
            onToggle={event => setOpen(event.currentTarget.open)}
          >
            <summary className="cursor-pointer font-semibold">{label('inspect')}</summary>
            {open && (
              <Records age={age} setAge={setAge} path={path + '/data'} data={data} {...props} />
            )}
          </details>
        </>
      )}
    </Resource>
  )
}

function Records({
  path,
  name,
  refresh,
  data,
  age,
  setAge,
}: DataProps & {
  data: SchemaSchoolData
  age: string | undefined
  setAge: (value: string) => void
}) {
  const { t: label, i18n } = useTranslation('school-family')
  const [confirm, setConfirm] = useState(false)
  const [state, setState] = useState<string>()
  const saving = state === 'saving'
  const format = (stamp: string) => new Date(stamp).toLocaleString(i18n.language)
  async function submit(method: 'DELETE' | 'PATCH', body: unknown) {
    setState('saving')
    try {
      await schoolSend(path, method, body)
      setConfirm(false)
      refresh()
    } catch {
      setState('error')
    }
  }
  function correct(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const age = Number(new FormData(form).get('age'))
    if (!Number.isInteger(age) || age < 6 || age > 15) {
      setState('ageError')
      form.querySelector('input')?.focus()
      return
    }
    void submit('PATCH', { age })
  }
  const remove = () => void submit('DELETE', { previous: data.previous })
  if (data.pending)
    return (
      <div className="space-y-2">
        <button className="school-action" type="button" onClick={remove} disabled={saving}>
          {label('retry')}
        </button>
        {state === 'error' && <p role="alert">{label('error')}</p>}
      </div>
    )
  return (
    <>
      {data.preferences && (
        <>
          <p>{label('learning')}</p>
          <p className="break-words">
            {label('savedGoal')} · {data.preferences.objective}
          </p>
          <form className="flex flex-wrap items-end gap-3" onSubmit={correct} noValidate>
            <Field
              label={label('actualAge')}
              error={state === 'ageError' ? label('ageError') : undefined}
            >
              <input
                type="number"
                className="school-field"
                name="age"
                value={age ?? data.preferences.age}
                onChange={event => setAge(event.target.value)}
                required
                min={6}
                max={15}
              />
            </Field>
            <button type="submit" className="school-action" disabled={saving}>
              {label('correct')}
            </button>
          </form>
        </>
      )}
      <h3 className="font-medium">{label('dataRecords')}</h3>
      {data.events.length ? (
        <ul className="space-y-2">
          {data.events.map(event => (
            <li key={event.event_id} className="break-words text-sm">
              <time dateTime={event.occurred_at}>{format(event.occurred_at)}</time>
              {' · '}
              {event.category === 'diagram' ? label('diagramRequest') : event.value}
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-muted-foreground">{label('noRecords')}</p>
      )}
      <button
        type="button"
        className="school-action text-destructive"
        onClick={() => setConfirm(true)}
        disabled={saving}
      >
        {label('removeData')}
      </button>
      {!confirm && state === 'error' && <p role="alert">{label('error')}</p>}
      <Dialog
        open={confirm}
        alert
        busy={saving}
        onClose={() => setConfirm(false)}
        title={label('confirmTitle', { name })}
        description={label('scope')}
        closeLabel={label('close')}
      >
        <p className="text-sm">{label('providerRemoval')}</p>
        <div className="mt-4 flex flex-wrap justify-end gap-3">
          <button
            data-autofocus
            type="button"
            className="school-action"
            onClick={() => setConfirm(false)}
            disabled={saving}
          >
            {label('cancel')}
          </button>
          <button
            type="button"
            className="school-action text-destructive"
            onClick={remove}
            disabled={saving}
          >
            {label('removeNow')}
          </button>
        </div>
        {state === 'error' && <p role="alert">{label('error')}</p>}
      </Dialog>
    </>
  )
}
