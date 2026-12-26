'use client'

import Link from 'next/link'
import { usePathname, useRouter, useSearchParams } from 'next/navigation'
import { useTransition, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { ChevronLeft } from 'lucide-react'
import type { SchemaSchoolChild } from '@/contracts/generated/api'
import { scopedUrl } from '@/lib/workspace-scope'
import { Resource } from '../parent/Resource'
import { field } from './NewBook'

export function MaterialParent({
  title,
  children,
}: {
  title: string
  children: (student: SchemaSchoolChild) => ReactNode
}) {
  const { t: label } = useTranslation('school-textbooks')
  const router = useRouter()
  const path = usePathname()
  const params = useSearchParams()
  const [switching, switchLearner] = useTransition()
  return (
    <section className="mx-auto max-w-5xl space-y-5 p-4 md:p-8">
      <Link href="/school/parent" className="school-action">
        <ChevronLeft size={18} aria-hidden />
        {label('back')}
      </Link>
      <Resource<SchemaSchoolChild[]> path="/students">
        {students => {
          const permitted = students.filter(s => s.permissions.includes('assign_materials'))
          const id = params.get('student') ?? permitted[0]?.student_id
          const selected = permitted.find(s => s.student_id === id)
          return (
            <>
              <div className="flex flex-wrap items-end justify-between gap-4">
                <h1 className="text-3xl font-semibold tracking-tight">{title}</h1>
                {permitted.length > 0 && (
                  <label className="w-full min-w-0 sm:w-64">
                    {label('learner')}
                    <select
                      className={field}
                      value={selected?.student_id ?? ''}
                      disabled={switching}
                      onChange={event => {
                        const next = path + '?student=' + encodeURIComponent(event.target.value)
                        switchLearner(() => router.replace(scopedUrl(next)))
                      }}
                    >
                      {!selected && (
                        <option value="" disabled>
                          {label('choose')}
                        </option>
                      )}
                      {permitted.map(student => (
                        <option key={student.student_id} value={student.student_id}>
                          {student.name}
                        </option>
                      ))}
                    </select>
                  </label>
                )}
              </div>
              {switching ? (
                <p role="status">{label('loading')}</p>
              ) : selected ? (
                <div key={id}>{children(selected)}</div>
              ) : (
                <p role="alert">{label('noAccess')}</p>
              )}
            </>
          )
        }}
      </Resource>
    </section>
  )
}
