'use client'

import { useRef, useState, type FormEvent, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { Dialog } from '@/shared/ui/Dialog'
import { Field } from '@/shared/ui/Field'
import { randomUuid } from '@/lib/random-uuid'
import { isApiError } from '@/shared/api/errors'
import { schoolSend } from '../api'

export function NewChild({ children, refresh }: { children: ReactNode; refresh: () => void }) {
  const { t: label } = useTranslation('school-family')
  const [open, setOpen] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const pending = useRef<{ username: string; request_id: string } | null>(null)
  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const values = new FormData(form)
    const username = String(values.get('username')).trim()
    const password = String(values.get('password'))
    if (!/^[a-zA-Z0-9._-]{3,64}$/.test(username)) {
      setError('invalidUser')
      form.querySelector<HTMLInputElement>('[name=username]')?.focus()
      return
    }
    if (password.length < 8 || new TextEncoder().encode(password).length > 72) {
      setError('invalidPassword')
      form.querySelector<HTMLInputElement>('[name=password]')?.focus()
      return
    }
    setSaving(true)
    setError('')
    if (pending.current?.username !== username)
      pending.current = { username, request_id: randomUuid() }
    try {
      await schoolSend('/students', 'POST', { ...pending.current, password })
      pending.current = null
      setOpen(false)
      refresh()
    } catch (error) {
      setError(isApiError(error) && error.code === 'ACCOUNT_CONFLICT' ? 'taken' : 'error')
    } finally {
      setSaving(false)
    }
  }
  return (
    <>
      <button
        type="button"
        className="school-primary"
        onClick={() => {
          setOpen(true)
          setError('')
        }}
      >
        {children}
      </button>
      <Dialog
        open={open}
        title={label('addChild')}
        closeLabel={label('close')}
        description={label('accountNotice')}
        busy={saving}
        onClose={() => setOpen(false)}
      >
        <form className="space-y-4" onSubmit={create} noValidate>
          <Field
            label={label('userName')}
            error={error === 'invalidUser' || error === 'taken' ? label(error) : undefined}
          >
            <input
              name="username"
              className="school-field"
              data-autofocus
              autoComplete="off"
              maxLength={64}
              required
            />
          </Field>
          <Field
            label={label('newPassword')}
            error={error === 'invalidPassword' ? label(error) : undefined}
          >
            <input
              name="password"
              className="school-field"
              type="password"
              autoComplete="new-password"
              required
            />
          </Field>
          {error && (
            <p role="alert" className={error === 'error' ? 'text-destructive' : 'sr-only'}>
              {label(error)}
            </p>
          )}
          <button type="submit" disabled={saving} className="school-primary">
            {label(saving ? 'saving' : 'create')}
          </button>
        </form>
      </Dialog>
    </>
  )
}
