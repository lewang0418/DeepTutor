'use client'

import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import type { SchemaSchoolAccount } from '@/contracts/generated/api'
import { schoolSend } from '../api'
import { Links } from './Links'
import { Resource } from './Resource'

export function AccessPanel() {
  const { t: label } = useTranslation('school-family')
  const [state, setState] = useState<'saving' | 'saved' | 'error'>()
  async function toggle(user: SchemaSchoolAccount, refresh: () => void) {
    setState('saving')
    try {
      await schoolSend('/admin/parents/' + encodeURIComponent(user.user_id), 'PUT', {
        enabled: !user.parent,
      })
      setState('saved')
      refresh()
    } catch {
      setState('error')
    }
  }
  return (
    <div className="mx-auto max-w-3xl space-y-6 p-4 md:p-8">
      <h1 className="text-3xl font-semibold tracking-tight">{label('admin')}</h1>
      <section className="space-y-3">
        <h2 className="text-xl font-semibold">{label('parent')}</h2>
        <p className="text-muted-foreground">{label('intro')}</p>
        <p role={state === 'error' ? 'alert' : 'status'}>{state && label(state)}</p>
        <Resource<SchemaSchoolAccount[]> path="/admin/accounts">
          {(accounts, refresh) => {
            const adults = accounts.filter(user => !user.learner)
            return adults.length ? (
              <>
                {' '}
                <ul className="divide-y divide-border rounded-2xl border border-border bg-card">
                  {adults.map(user => (
                    <li
                      key={user.user_id}
                      className="flex flex-wrap items-center justify-between gap-3 p-4"
                    >
                      <strong className="break-all">{user.name}</strong>
                      <button
                        type="button"
                        disabled={state === 'saving'}
                        onClick={() => void toggle(user, refresh)}
                        className={user.parent ? 'school-action' : 'school-primary'}
                      >
                        {label(user.parent ? 'revoke' : 'grant')}{' '}
                        <span className="sr-only">{user.name}</span>
                      </button>
                    </li>
                  ))}
                </ul>
                <Links accounts={accounts} />
              </>
            ) : (
              <p>{label('noAccounts')}</p>
            )
          }}
        </Resource>
      </section>
    </div>
  )
}
