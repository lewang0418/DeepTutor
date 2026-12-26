'use client'

import { usePathname, useRouter } from 'next/navigation'
import { useEffect, useLayoutEffect, useState, type ReactNode } from 'react'
import { I18nextProvider, useTranslation } from 'react-i18next'
import { scopedUrl } from '@/lib/workspace-scope'
import { useSchoolSession } from './SchoolAccess'
import { bindSchoolPrincipal } from './api'
import { schoolLocale } from './locale'

export function SchoolWorkspace({ children }: { children: ReactNode }) {
  const session = useSchoolSession()
  const path = usePathname()
  const router = useRouter()
  const portal = path.startsWith('/school/parent')
    ? 'parent'
    : path.startsWith('/school/admin')
      ? 'admin'
      : 'learner'
  const { t: schoolText } = useTranslation('school', {
    lng: portal === 'learner' ? 'fi' : undefined,
  })
  const permitted = session.status === 'ready' && session.portal === portal && path !== '/school'
  const actor = permitted ? session.actor : undefined
  useLayoutEffect(() => bindSchoolPrincipal(actor), [actor])
  const target =
    session.status === 'ready' && !permitted
      ? '/school/' + (session.portal === 'learner' ? 'today' : session.portal)
      : null
  useEffect(() => {
    if (target) router.replace(scopedUrl(target))
  }, [router, target])
  if (!permitted || session.status !== 'ready') {
    return (
      <p role="status" className="p-6" lang={portal === 'learner' ? 'fi' : undefined}>
        {schoolText(session.status === 'unavailable' ? 'unavailable' : 'loading')}
      </p>
    )
  }
  return (
    <div
      key={session.key}
      hidden={session.concealed}
      className="school-page h-full min-w-0 overflow-auto bg-background text-foreground"
    >
      <SchoolLanguage learner={portal === 'learner'}>
        {session.reconnecting && <Reconnecting />}
        {children}
      </SchoolLanguage>
    </div>
  )
}

function Reconnecting() {
  const { t: lessonText } = useTranslation('school-lessons', { lng: 'fi' })
  return (
    <p role="status" lang="fi" className="mx-auto max-w-5xl px-4 pt-4">
      {lessonText('reconnecting')}
    </p>
  )
}

function SchoolLanguage({ children, learner }: { children: ReactNode; learner: boolean }) {
  const { i18n } = useTranslation()
  const [local] = useState(() => schoolLocale(i18n, learner ? 'fi' : 'en'))
  const [language, setLanguage] = useState('en')
  if (learner) return <I18nextProvider i18n={local}>{children}</I18nextProvider>
  const next = language === 'en' ? 'fi' : 'en'
  const schoolText = local.getFixedT(language, 'school')
  return (
    <I18nextProvider i18n={local}>
      <div lang={language}>
        <div className="mx-auto flex max-w-5xl justify-end px-4 pt-3 md:px-8">
          <button
            type="button"
            className="school-action"
            lang={next}
            onClick={() => {
              void local.changeLanguage(next).then(() => setLanguage(next))
            }}
          >
            {schoolText('language')}
          </button>
        </div>
        {children}
      </div>
    </I18nextProvider>
  )
}
