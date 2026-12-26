'use client'

import { BookOpenCheck, ChevronRight, Plus } from 'lucide-react'
import Link from 'next/link'
import { useTranslation } from 'react-i18next'
import type { SchemaSchoolChild } from '@/contracts/generated/api'
import { FamilyOverview } from '../insights/FamilyOverview'
import { Resource } from './Resource'
import { NewChild } from './NewChild'

export function Family() {
  const { t: label } = useTranslation('school-family')
  return (
    <div className="mx-auto max-w-5xl space-y-6 p-4 md:p-8">
      <h1 className="text-3xl font-semibold tracking-tight">{label('family')}</h1>
      <section className="space-y-4">
        <Resource<SchemaSchoolChild[]> path="/students">
          {(children, refresh) => (
            <>
              <FamilyOverview students={children} />
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h2 className="text-xl font-semibold">{label('children')}</h2>
                <NewChild refresh={refresh}>
                  <Plus size={18} aria-hidden />
                  {label('addChild')}
                </NewChild>
              </div>
              {children.length ? (
                <ul className="grid gap-4 md:grid-cols-2">
                  {children.map(child => (
                    <li key={child.student_id} className="min-w-0">
                      <Link
                        prefetch={false}
                        href={'/school/parent/students/' + encodeURIComponent(child.student_id)}
                        className="flex items-center gap-4 rounded-2xl border border-border bg-card p-5 hover:border-foreground/50"
                      >
                        <span
                          aria-hidden
                          className="grid size-12 shrink-0 place-items-center rounded-full bg-muted text-xl font-semibold"
                        >
                          {child.name[0]?.toUpperCase()}
                        </span>
                        <span className="flex-1 break-all font-semibold">
                          {child.name}
                          <span className="mt-1 block break-normal text-sm font-normal text-muted-foreground">
                            {label('openProfile')}
                          </span>
                        </span>
                        <ChevronRight aria-hidden size={18} />
                      </Link>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="flex flex-col items-center gap-3 rounded-2xl border border-border bg-card p-10 text-center">
                  <BookOpenCheck aria-hidden className="text-muted-foreground" />
                  <p>{label('empty')}</p>
                </div>
              )}
            </>
          )}
        </Resource>
      </section>
    </div>
  )
}
