'use client'

import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { usePathname } from 'next/navigation'
import { useModules } from '@/hooks/useModules'
import { AUTH_BOUNDARY_KEY, fetchAuthStatus } from '@/lib/auth'
import { loadToday, mayLoadToday } from './access'

type Status = 'loading' | 'unavailable' | 'ready'
const Access = createContext<Status>('loading')
export const useSchoolAccess = () => useContext(Access)

export function SchoolAccess({ children }: { children: ReactNode }) {
  const { modules, error } = useModules()
  const pathname = usePathname()
  const inSchool = pathname === '/school' || pathname.startsWith('/school/')
  const [result, setResult] = useState<{ inSchool: boolean; status: Status }>()

  // A retry or a route transition must establish access again.
  if (result && (error || result.inSchool !== inSchool)) setResult(undefined)

  useEffect(() => {
    if (!modules || error) return
    let active: AbortController
    const refresh = () => {
      active?.abort()
      active = new AbortController()
      const { signal } = active
      void fetchAuthStatus()
        .then(auth => !signal.aborted && mayLoadToday(auth, modules) && loadToday(signal))
        .catch(() => false)
        .then(allowed => {
          if (!signal.aborted) setResult({ inSchool, status: allowed ? 'ready' : 'unavailable' })
        })
    }
    function onStorage(event: StorageEvent) {
      if (event.key !== AUTH_BOUNDARY_KEY) return
      setResult({ inSchool, status: 'loading' })
      refresh()
    }
    // useModules already refreshes on focus. Keep controls mounted during that check.
    refresh()
    window.addEventListener('storage', onStorage)
    return () => {
      active.abort()
      window.removeEventListener('storage', onStorage)
    }
  }, [modules, error, inSchool])

  const status = error ? 'unavailable' : result?.inSchool === inSchool ? result.status : 'loading'
  return <Access.Provider value={status}>{children}</Access.Provider>
}
