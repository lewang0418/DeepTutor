'use client'

import { useCallback, useEffect, useRef, useState } from 'react'

import { AUTH_BOUNDARY_KEY } from '@/lib/auth'
import { isApiError } from '@/shared/api/errors'
import { schoolGet, schoolSend } from '../api'

type Snapshot<T> = {
  path: string
  value?: T
  denied?: boolean
  stale?: boolean
  status: 'failed' | 'ready' | 'saving' | 'refreshing'
}
type Edit = { endpoint: string; body: unknown }

export function usePrivateReport<T>(path: string | null, interval = 0, keepSummary = false) {
  const [snapshot, setSnapshot] = useState<Snapshot<T>>()
  const current = useRef<AbortController | null>(null)
  const saving = useRef(false)

  const load = useCallback(
    async (edit?: Edit) => {
      if (!path || saving.current) return
      current.current?.abort()
      const active = new AbortController()
      current.current = active
      saving.current = Boolean(edit)
      const { signal } = active
      setSnapshot(old =>
        old?.path === path ? { ...old, status: edit ? 'saving' : 'refreshing' } : undefined
      )
      try {
        const value = edit
          ? await schoolSend<T>(edit.endpoint, 'PUT', edit.body, signal)
          : await schoolGet<T>(path, signal)
        if (!signal.aborted) setSnapshot({ path, value, status: 'ready' })
      } catch (error) {
        if (signal.aborted) return
        const failure = isApiError(error) ? error : null
        const denied = [401, 403, 404].includes(failure?.status ?? 0)
        // Keep only an explicitly opted-in summary on a temporary outage.
        // Never restore data on a denial, a switch of child or a fresh page visit.
        setSnapshot(old =>
          keepSummary &&
          !edit &&
          !denied &&
          failure?.retryable &&
          old?.path === path &&
          old.value !== undefined
            ? { ...old, status: 'failed', stale: true }
            : { path, status: 'failed', denied }
        )
      } finally {
        if (!signal.aborted) {
          current.current = null
          saving.current = false
        }
      }
    },
    [path, keepSummary]
  )

  useEffect(() => {
    const refresh = () => {
      void load()
    }
    const hide = () => {
      current.current?.abort()
      current.current = null
      saving.current = false
      setSnapshot(undefined)
    }
    const onUserChange = (event: StorageEvent) => {
      if (event.key === AUTH_BOUNDARY_KEY) hide()
    }
    const visibility = () => {
      if (document.hidden) hide()
      else refresh()
    }
    // Never retain private reports in browser storage or a restored page snapshot.
    const timer = interval
      ? window.setInterval(() => {
          if (!document.hidden && !current.current) refresh()
        }, interval)
      : null
    if (!document.hidden) refresh()
    document.addEventListener('visibilitychange', visibility)
    window.addEventListener('storage', onUserChange)
    window.addEventListener('pagehide', hide)
    window.addEventListener('pageshow', refresh)
    window.addEventListener('focus', refresh)
    return () => {
      current.current?.abort()
      current.current = null
      saving.current = false
      if (timer !== null) window.clearInterval(timer)
      document.removeEventListener('visibilitychange', visibility)
      window.removeEventListener('storage', onUserChange)
      window.removeEventListener('pagehide', hide)
      window.removeEventListener('pageshow', refresh)
      window.removeEventListener('focus', refresh)
    }
  }, [load, interval])

  const state = snapshot?.path === path ? snapshot : undefined
  return {
    value: state?.value,
    denied: Boolean(state?.denied),
    stale: Boolean(state?.stale),
    status: !path ? 'failed' : (state?.status ?? 'loading'),
    retry: () => {
      void load()
    },
    edit: (endpoint: string, body: unknown) => {
      void load({ endpoint, body })
    },
  }
}
