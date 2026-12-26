'use client'

import { PrivacyNotice } from './student/PrivacyNotice'
import { useSchoolSession } from './SchoolAccess'
import { DueReviews, ProgressLinks } from './mastery/DueReviews'
import { TodayAssignments } from './assignments/TodayAssignments'
import { BookOpenCheck } from 'lucide-react'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'

export function Today() {
  const session = useSchoolSession()
  const assignments = session.status === 'ready' ? session.today?.assignments : undefined
  const [language, setLanguage] = useState<'fi' | 'en'>('fi')
  const { t: schoolText } = useTranslation('school', { lng: language })
  const english = language === 'en'
  return (
    <section lang={language} className="h-full overflow-auto bg-background text-foreground">
      <div className="mx-auto max-w-4xl space-y-6 p-5 md:p-8">
        <header className="flex flex-wrap items-center justify-between gap-3">
          <h1 className="text-3xl font-semibold tracking-tight">{schoolText('today')}</h1>
          <button
            type="button"
            lang={english ? 'fi' : 'en'}
            className="min-h-11 min-w-11 rounded-lg border border-border px-4 font-medium hover:bg-muted focus-visible:outline-2"
            onClick={() => setLanguage(english ? 'fi' : 'en')}
          >
            {schoolText('language')}
          </button>
        </header>
        {assignments?.length ? (
          <>
            <TodayAssignments assignments={assignments} />
            <DueReviews />
          </>
        ) : (
          <div className="flex flex-col items-center gap-4 rounded-2xl border border-border bg-card px-5 py-12 text-center text-card-foreground">
            <span className="rounded-full bg-muted p-4">
              <BookOpenCheck size={32} aria-hidden />
            </span>
            <p className="text-xl font-medium">{schoolText('empty')}</p>
          </div>
        )}
        <ProgressLinks />
        <PrivacyNotice language={language} />
      </div>
    </section>
  )
}
