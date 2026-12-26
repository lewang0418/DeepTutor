'use client'

import { useTranslation } from 'react-i18next'
import { useSchoolSession } from '../SchoolAccess'
import { TodayAssignments } from './TodayAssignments'

export function MyAssignments() {
  const { t: label } = useTranslation('school-assignments', { lng: 'fi' })
  const session = useSchoolSession()
  return (
    <div lang="fi" className="mx-auto max-w-4xl space-y-4 p-4 md:p-8">
      <h1 className="text-3xl font-semibold tracking-tight">{label('mine')}</h1>
      {session.status === 'ready' && session.today ? (
        <TodayAssignments assignments={session.today.assignments} full />
      ) : (
        <p role="status">{label('loading')}</p>
      )}
    </div>
  )
}
