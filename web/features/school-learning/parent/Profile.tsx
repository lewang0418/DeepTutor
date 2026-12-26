'use client'

import Link from 'next/link'
import { useState } from 'react'
import { ArrowLeft, BookOpen, ClipboardList } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import type {
  SchemaSchoolChild,
  SchemaSchoolPreferences,
  SchemaCollectionPolicy,
  SchemaProcessingNotice,
} from '@/contracts/generated/api'
import { Resource } from './Resource'
import { DailyTime, Preferences, Proposal } from './Preferences'
import { StudentData } from './StudentData'
import { Collection, Providers } from './Privacy'

export function Profile({ studentId }: { studentId: string }) {
  const { t: label } = useTranslation('school-family')
  const { t: progressText } = useTranslation('school-mastery')
  const path = '/students/' + encodeURIComponent(studentId)
  const [collectionVersion, setCollectionVersion] = useState(0)
  return (
    <div className="mx-auto max-w-3xl space-y-5 p-4 md:p-8">
      <Link
        href="/school/parent"
        prefetch={false}
        className="inline-flex min-h-11 items-center gap-2 text-sm text-muted-foreground hover:text-foreground"
      >
        <ArrowLeft size={16} aria-hidden />
        {label('children')}
      </Link>
      <Resource<SchemaSchoolChild> path={path}>
        {(student, refreshChild) => {
          const can = (right: string) => student.permissions.includes(right)
          return (
            <>
              <h1 className="break-all text-3xl font-semibold tracking-tight">{student.name}</h1>
              {can('assign_materials') && (
                <nav aria-label={label('assign_materials')} className="flex flex-wrap gap-3">
                  <Link
                    href={
                      '/school/parent/textbooks?student=' + encodeURIComponent(student.student_id)
                    }
                    prefetch={false}
                    className="school-action"
                  >
                    <BookOpen size={18} aria-hidden />
                    {label('textbooks')}
                  </Link>
                  <Link
                    href={
                      '/school/parent/assignments?student=' + encodeURIComponent(student.student_id)
                    }
                    prefetch={false}
                    className="school-action"
                  >
                    <ClipboardList size={18} aria-hidden />
                    {label('assignments')}
                  </Link>
                </nav>
              )}
              {can('manage_learning_profile') && (
                <Resource<SchemaSchoolPreferences> path={path + '/preferences'}>
                  {(preferences, refresh) => (
                    <>
                      <Preferences
                        value={preferences}
                        path={path}
                        canSetTime={can('manage_learning_time')}
                      />
                      <Proposal key={collectionVersion} path={path} refresh={refresh} />
                    </>
                  )}
                </Resource>
              )}
              {can('manage_learning_time') && !can('manage_learning_profile') && (
                <DailyTime path={path} />
              )}
              {can('manage_data_retention') && (
                <details className="school-card">
                  <summary className="cursor-pointer font-semibold">{label('collection')}</summary>
                  <Resource<SchemaCollectionPolicy> path={path + '/controls'}>
                    {settings => (
                      <Collection
                        value={settings}
                        path={path}
                        onSaved={() => setCollectionVersion(version => version + 1)}
                      />
                    )}
                  </Resource>
                </details>
              )}
              {can('manage_external_processing') && (
                <details className="school-card">
                  <summary className="cursor-pointer font-semibold">{label('processing')}</summary>
                  <Resource<SchemaProcessingNotice[]> path={path + '/processing'}>
                    {(notices, refresh) => (
                      <Providers notices={notices} path={path} refresh={refresh} />
                    )}
                  </Resource>
                </details>
              )}
              {can('view_reports') && can('manage_student_data') && (
                <Link
                  href={
                    '/school/parent/evaluation?student=' + encodeURIComponent(student.student_id)
                  }
                  prefetch={false}
                  className="school-action"
                >
                  {progressText('assessment')}
                </Link>
              )}
              {can('manage_student_data') && (
                <StudentData
                  collectionVersion={collectionVersion}
                  path={path}
                  name={student.name}
                  refresh={refreshChild}
                />
              )}
              <details className="school-card">
                <summary className="cursor-pointer font-semibold">{label('accessOnly')}</summary>
                <ul className="list-inside list-disc">
                  {student.permissions.map(permission => (
                    <li key={permission}>{label(permission)}</li>
                  ))}
                </ul>
              </details>
            </>
          )
        }}
      </Resource>
    </div>
  )
}
