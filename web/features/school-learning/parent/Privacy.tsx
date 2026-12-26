'use client'

import { useState, type FormEvent } from 'react'
import { useTranslation } from 'react-i18next'
import { isApiError } from '@/shared/api/errors'
import { Field } from '@/shared/ui/Field'
import type { SchemaCollectionPolicy, SchemaProcessingNotice } from '@/contracts/generated/api'
import { schoolSend } from '../api'

const categories = ['progress', 'reasoning', 'suggestions'] as const

export function Collection({
  value,
  path,
  onSaved,
}: {
  value: SchemaCollectionPolicy
  path: string
  onSaved: () => void
}) {
  const { t: label } = useTranslation('school-family')
  const [state, setState] = useState<string>()
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const data = new FormData(form)
    const retention_days = Number(data.get('days'))
    if (!Number.isInteger(retention_days) || retention_days < 1 || retention_days > 3650) {
      setState('daysError')
      form.querySelector<HTMLInputElement>('input[type=number]')?.focus()
      return
    }
    const body: SchemaCollectionPolicy = {
      retention_days,
      progress: data.has('progress'),
      suggestions: data.has('suggestions'),
      reasoning: data.has('reasoning'),
    }
    setState('saving')
    try {
      await schoolSend(path + '/controls', 'PUT', body)
      setState('saved')
      onSaved()
    } catch {
      setState('error')
    }
  }
  return (
    <form onSubmit={save} onChange={() => setState(undefined)} noValidate className="space-y-4">
      <p className="text-sm text-muted-foreground">{label('required')}</p>
      <fieldset disabled={state === 'saving'}>
        <legend className="font-medium">{label('optional')}</legend>
        {categories.map(name => (
          <label key={name} className="school-option">
            <input type="checkbox" name={name} defaultChecked={value[name]} />
            {label(name)}
          </label>
        ))}
      </fieldset>
      <Field
        label={label('retention')}
        error={state === 'daysError' ? label('daysError') : undefined}
        hint={label('retentionHint')}
      >
        <input
          type="number"
          name="days"
          className="school-field"
          defaultValue={value.retention_days}
          min={1}
          max={3650}
          required
        />
      </Field>
      <button className="school-primary" type="submit" disabled={state === 'saving'}>
        {label('save')}
      </button>
      <p role={state === 'error' || state === 'daysError' ? 'alert' : 'status'}>
        {state && label(state)}
      </p>
    </form>
  )
}

export function Providers({
  notices,
  path,
  refresh,
}: {
  notices: SchemaProcessingNotice[]
  path: string
  refresh: () => void
}) {
  const { t: label } = useTranslation('school-family')
  const [state, setState] = useState<string>()
  async function change(row: SchemaProcessingNotice) {
    setState('saving')
    try {
      await schoolSend(path + '/processing', 'PUT', {
        purpose: row.purpose,
        provider: row.provider,
        enabled: !row.enabled,
        approval_token: row.enabled ? undefined : row.approval_token,
      })
      refresh()
    } catch (error) {
      setState(
        !row.enabled && isApiError(error) && (error.status === 409 || error.status === 503)
          ? 'processingChanged'
          : 'error'
      )
    }
  }
  return (
    <>
      <p className="text-sm text-muted-foreground">{label('unknown')}</p>
      <ul className="divide-y divide-border">
        {notices.map(row => (
          <li key={row.purpose} className="flex flex-wrap items-center justify-between gap-3 py-4">
            <div className="min-w-0 space-y-1">
              <h3 className="font-medium">{label(row.purpose)}</h3>
              <p className="break-all text-sm">{row.provider ?? label('unconfigured')}</p>
              <p className="text-sm text-muted-foreground">
                {row.categories.map(key => label(key)).join(' · ')}
              </p>
            </div>
            <button
              type="button"
              className="school-action"
              disabled={
                state === 'saving' ||
                (!row.enabled &&
                  (!row.provider || !row.approval_token || state === 'processingChanged'))
              }
              onClick={() => void change(row)}
            >
              {label(row.enabled ? 'stop' : 'allow')}{' '}
              <span className="sr-only">{label(row.purpose)}</span>
            </button>
          </li>
        ))}
      </ul>
      {state === 'processingChanged' ? (
        <div role="alert">
          {label('processingChanged')}{' '}
          <button type="button" className="school-action" onClick={refresh}>
            {label('refreshProcessing')}
          </button>
        </div>
      ) : (
        <p role={state === 'error' ? 'alert' : 'status'}>{state && label(state)}</p>
      )}
    </>
  )
}
