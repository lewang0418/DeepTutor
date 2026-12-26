import type { ReactNode } from 'react'
import { SchoolWorkspace } from '@/features/school-learning/SchoolWorkspace'

export const metadata = { robots: { index: false, follow: false } }

export default function SchoolLayout({ children }: { children: ReactNode }) {
  return <SchoolWorkspace>{children}</SchoolWorkspace>
}
