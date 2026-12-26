'use client'

import { BookOpen } from 'lucide-react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { useTranslation } from 'react-i18next'
import { useSchoolAccess } from './SchoolAccess'

export function SchoolLink({ collapsed }: { collapsed: boolean }) {
  const pathname = usePathname()
  const { t: schoolText } = useTranslation('school')
  const access = useSchoolAccess()
  if (access !== 'ready') return null
  return (
    <Link
      href="/school"
      prefetch={false}
      aria-current={pathname.startsWith('/school') ? 'page' : undefined}
      className="flex min-h-11 min-w-11 shrink-0 items-center gap-2 rounded-lg px-3 text-sm text-foreground hover:bg-muted focus-visible:outline-2 aria-[current=page]:bg-muted"
    >
      <BookOpen size={18} aria-hidden className="shrink-0" />
      <span className={collapsed ? 'sr-only' : undefined}>{schoolText('title')}</span>
    </Link>
  )
}
