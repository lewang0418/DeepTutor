'use client'

import type { SchemaSchoolAccount, SchemaSchoolLink } from '@/contracts/generated/api'
import { Field } from '@/shared/ui/Field'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { schoolSend } from '../api'
import { Resource } from './Resource'

const rights = {
  schoolRights: [
    'manage_learning_profile',
    'manage_learning_time',
    'manage_data_retention',
    'manage_external_processing',
    'manage_student_data',
  ],
  hostRights: ['assign_materials', 'manage_restrictions', 'view_reports', 'reset_credentials'],
}

export function Links({ accounts }: { accounts: SchemaSchoolAccount[] }) {
  const { t: label } = useTranslation('school-family')
  const [parent, chooseParent] = useState('')
  const [student, chooseStudent] = useState('')
  const [message, setMessage] = useState<'saved' | 'saving' | 'error'>()
  const parents = accounts.filter(row => row.parent)
  const students = accounts.filter(row => row.learner)
  const options = (rows: SchemaSchoolAccount[]) => [
    <option key="" value="">
      {label('choose')}
    </option>,
    ...rows.map(row => (
      <option key={row.user_id} value={row.user_id}>
        {row.name}
      </option>
    )),
  ]
  return (
    <section className="space-y-4 pt-4">
      <h2 className="text-xl font-semibold">{label('permissions')}</h2>
      {!parents.length || !students.length ? (
        <p>{label('linkEmpty')}</p>
      ) : (
        <>
          <p className="text-muted-foreground">{label('linkAdvice')}</p>
          <div className="grid gap-3 sm:grid-cols-2">
            <Field label={label('adult')}>
              <select
                className="school-field"
                value={parent}
                onChange={event => {
                  chooseParent(event.target.value)
                  setMessage(undefined)
                }}
              >
                {options(parents)}
              </select>
            </Field>
            <Field label={label('child')}>
              <select
                className="school-field"
                value={student}
                onChange={event => {
                  chooseStudent(event.target.value)
                  setMessage(undefined)
                }}
              >
                {options(students)}
              </select>
            </Field>
          </div>
          {parent && student && (
            <Resource<SchemaSchoolLink[]> path="/admin/links">
              {(links, refresh) => {
                const link = links.find(
                  item => item.parent_id === parent && item.student_id === student
                )
                return (
                  <form
                    className="school-card"
                    key={parent + ':' + student}
                    onSubmit={async event => {
                      event.preventDefault()
                      const permissions = new FormData(event.currentTarget).getAll('permission')
                      setMessage('saving')
                      try {
                        await schoolSend(
                          '/admin/links/' +
                            encodeURIComponent(parent) +
                            '/' +
                            encodeURIComponent(student),
                          'PUT',
                          { permissions }
                        )
                        setMessage('saved')
                        refresh()
                      } catch {
                        setMessage('error')
                      }
                    }}
                  >
                    {Object.entries(rights).map(([group, names]) => (
                      <fieldset key={group} disabled={message === 'saving'}>
                        <legend className="font-medium">{label(group)}</legend>
                        {group === 'hostRights' && (
                          <p className="text-sm text-muted-foreground">{label('hostExplain')}</p>
                        )}
                        {names.map(name => (
                          <label key={name} className="school-option">
                            <input
                              type="checkbox"
                              name="permission"
                              value={name}
                              defaultChecked={link?.permissions.includes(name)}
                            />
                            {label(name)}
                          </label>
                        ))}
                      </fieldset>
                    ))}
                    <button
                      type="submit"
                      className="school-primary"
                      disabled={message === 'saving'}
                    >
                      {label('save')}
                    </button>
                  </form>
                )
              }}
            </Resource>
          )}
          <p role={message === 'error' ? 'alert' : 'status'}>{message && label(message)}</p>
        </>
      )}
    </section>
  )
}
