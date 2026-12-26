'use client'

import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { usePathname } from 'next/navigation'
import { useModules } from '@/hooks/useModules'
import {
  AUTH_BOUNDARY_KEY,
  fetchAuthStatus,
  invalidateAuthStatusCache,
  type AuthStatus,
} from '@/lib/auth'
import { requestJson } from '@/shared/api/client'
import { isApiError } from '@/shared/api/errors'
import { flushSync } from 'react-dom'
import type { SchemaSchoolPortal, SchemaSchoolToday } from '@/contracts/generated/api'
import { loadToday, mayLoadToday } from './access'

type Session =
  | {
      status: 'ready'
      portal: 'learner' | 'parent' | 'admin'
      key: string
      actor: string
      concealed?: boolean
      reconnecting?: string
      today?: SchemaSchoolToday
    }
  | { status: 'loading' | 'unavailable' }

const Access = createContext<Session>({ status: 'loading' })
export const useSchoolSession = () => useContext(Access)
export const useSchoolAccess = () => useSchoolSession().status

export function SchoolAccess({ children }: { children: ReactNode }) {
  const { modules, error } = useModules()
  const pathname = usePathname()
  const inSchool = pathname === '/school' || pathname.startsWith('/school/')
  const lesson = pathname.startsWith('/school/learn/') ? pathname : undefined
  const [result, setResult] = useState<{ inSchool: boolean; session: Session }>()
  const [concealed, setConcealed] = useState(false)

  // Never reuse a previous principal's data across a gate or route transition.
  const retrying = result?.session.status === 'ready' && result.session.reconnecting
  if (result && (error || result.inSchool !== inSchool || (retrying && retrying !== lesson))) {
    setResult(undefined)
  }

  useEffect(() => {
    if (!modules || error) return
    const inventory = modules
    let active: AbortController
    let refreshTimer: ReturnType<typeof setTimeout>
    async function resolve(signal: AbortSignal): Promise<Session> {
      // Another tab may have switched accounts while shared storage was disabled.
      const auth = inSchool
        ? await requestJson<AuthStatus>('/api/auth/status', { cache: 'no-store', signal })
        : await fetchAuthStatus()
      const denied = { status: 'unavailable' } as const
      if (signal.aborted || !auth?.enabled || !auth.authenticated || !auth.user_id) return denied
      const learner = mayLoadToday(auth, inventory)
      if (lesson) {
        // A confirmed change must clear the old draft even if the new
        // learner's assignment lookup then encounters a network failure.
        setResult(previous =>
          previous?.session.status === 'ready' &&
          (!learner || previous.session.actor !== auth.user_id)
            ? undefined
            : previous
        )
      }
      if (learner) {
        const today = await loadToday(signal, auth.user_id)
        return today
          ? { status: 'ready', portal: 'learner', key: auth.user_id, actor: auth.user_id, today }
          : denied
      }
      if (
        !inventory.some(m => m.id === 'school-learning' && m.installed && m.enabled) ||
        (auth.role !== 'admin' && auth.preset !== 'standard')
      )
        return denied
      const { portal, user_id, revision } = await requestJson<SchemaSchoolPortal>(
        '/api/school/me/access',
        { signal, cache: 'no-store', headers: { 'X-School-Principal': auth.user_id } }
      )
      if (auth.user_id !== user_id || (portal !== 'admin' && portal !== 'parent')) return denied
      return { status: 'ready', portal, key: `${user_id}-${portal}-${revision}`, actor: user_id }
    }
    function refresh() {
      clearTimeout(refreshTimer)
      active?.abort()
      active = new AbortController()
      const { signal } = active
      void resolve(signal)
        .then(session => {
          if (signal.aborted) return
          setResult({ inSchool, session })
          setConcealed(document.hidden)
          if (inSchool && session.status === 'ready') {
            refreshTimer = setTimeout(refresh, session.portal === 'parent' ? 5000 : 30000)
          }
        })
        .catch(failure => {
          if (signal.aborted) return
          const retryable =
            isApiError(failure) &&
            failure.retryable &&
            ((failure.status === undefined && failure.code === 'network_error') ||
              failure.status === 408 ||
              failure.status === 429 ||
              (failure.status ?? 0) >= 500)
          // Only an already mounted exercise can keep its local draft.
          // Hidden work stays concealed until a fresh authorised response.
          setResult(previous => {
            const session = previous?.session
            if (
              retryable &&
              lesson &&
              session?.status === 'ready' &&
              session.portal === 'learner'
            ) {
              return { inSchool, session: { ...session, reconnecting: lesson } }
            }
            return { inSchool, session: { status: 'unavailable' } }
          })
          if (inSchool && retryable) refreshTimer = setTimeout(refresh, 5000)
        })
    }
    function onBoundary() {
      setResult(undefined)
      refresh()
    }
    function onVisibility() {
      if (!inSchool) return
      if (document.hidden) {
        setConcealed(true)
        active.abort()
        clearTimeout(refreshTimer)
      } else refresh()
    }
    function onStorage(event: StorageEvent) {
      if (event.key === AUTH_BOUNDARY_KEY) onBoundary()
    }
    // A cached document can come back without a new server navigation.
    function onHide(event: PageTransitionEvent) {
      if (!event.persisted) return
      active.abort()
      clearTimeout(refreshTimer)
      flushSync(() => setResult(undefined))
    }
    function onShow(event: PageTransitionEvent) {
      if (!event.persisted) return
      invalidateAuthStatusCache()
      onBoundary()
    }
    // useModules already refreshes on focus. Keep controls mounted during that check.
    refresh()
    if (inSchool) window.addEventListener('online', refresh)
    window.addEventListener('storage', onStorage)
    window.addEventListener(AUTH_BOUNDARY_KEY, onBoundary)
    window.addEventListener('pagehide', onHide)
    window.addEventListener('pageshow', onShow)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      active.abort()
      clearTimeout(refreshTimer)
      window.removeEventListener('online', refresh)
      window.removeEventListener('storage', onStorage)
      window.removeEventListener(AUTH_BOUNDARY_KEY, onBoundary)
      window.removeEventListener('pagehide', onHide)
      window.removeEventListener('pageshow', onShow)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [modules, error, inSchool, lesson])

  const session: Session = error
    ? { status: 'unavailable' }
    : result?.inSchool === inSchool
      ? result.session
      : { status: 'loading' }
  return (
    <Access.Provider
      value={session.status === 'ready' && concealed ? { ...session, concealed } : session}
    >
      {children}
    </Access.Provider>
  )
}
