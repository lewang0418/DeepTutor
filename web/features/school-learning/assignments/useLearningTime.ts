'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import type { SchemaTimeBalance as TimeBalance, SchemaActivity } from '@/contracts/generated/api'
import { randomUuid } from '@/lib/random-uuid'
import { apiFetch } from '@/shared/api/client'
import { schoolGet, schoolHeaders, schoolSend } from '../api'

const beatMs = 15000
const idleMs = 90000

export function useLearningTime(assignmentId: string, scopeVersion: number, active: boolean) {
  const path = '/assignments/' + encodeURIComponent(assignmentId)
  const key = path + '/time?scope_version=' + scopeVersion
  const [result, setResult] = useState<{ key: string; value: TimeBalance | null }>()
  const requestId = useRef(0)
  const execute = useCallback(
    async (operation: () => Promise<TimeBalance>, propagate = false) => {
      const current = ++requestId.current
      return operation()
        .then(data => {
          if (current === requestId.current) setResult({ key, value: data })
          return data
        })
        .catch(error => {
          if (current === requestId.current) setResult({ key, value: null })
          if (propagate) throw error
          return null
        })
    },
    [key]
  )
  const invalidate = useCallback(() => {
    requestId.current++
  }, [])
  const refresh = useCallback(async () => {
    await execute(() => schoolGet<TimeBalance>(key))
  }, [execute, key])
  const resume = useCallback(async () => {
    await execute(
      () => schoolSend<TimeBalance>(path + '/continue', 'POST', { scope_version: scopeVersion }),
      true
    )
  }, [execute, path, scopeVersion])

  useEffect(() => {
    if (!active) {
      void refresh()
      return invalidate
    }
    const device = randomUuid()
    let lastInput = performance.now()
    let timer: number | undefined
    let started = false
    let mounted = true
    const data = (on: boolean): SchemaActivity => ({
      device_id: device,
      scope_version: scopeVersion,
      active: on,
    })
    function pause() {
      window.clearTimeout(timer)
      if (!started) return
      started = false
      requestId.current++
      // Page exits are best effort. The server independently expires stale devices.
      void apiFetch('/api/school' + path + '/heartbeat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...schoolHeaders() },
        cache: 'no-store',
        keepalive: true,
        body: JSON.stringify(data(false)),
        skipAuthRedirect: true,
      }).catch(() => {})
    }
    async function heartbeat() {
      window.clearTimeout(timer)
      if (document.hidden || performance.now() - lastInput >= idleMs) {
        pause()
        return
      }
      started = true
      const state = await execute(() =>
        schoolSend<TimeBalance>(path + '/heartbeat', 'POST', data(true))
      )
      if (!mounted || !started) return
      if (state?.stopped) {
        started = false
        return
      }
      const delay =
        state?.remaining_seconds === null || !state
          ? beatMs
          : Math.min(beatMs, state.remaining_seconds * 1000)
      timer = window.setTimeout(() => void heartbeat(), delay)
    }
    function change() {
      if (document.hidden) pause()
      else {
        lastInput = performance.now()
        void heartbeat()
      }
    }
    function activity() {
      lastInput = performance.now()
      if (!started && !document.hidden) void heartbeat()
    }
    void heartbeat()
    document.addEventListener('visibilitychange', change)
    window.addEventListener('pagehide', pause)
    window.addEventListener('pageshow', change)
    window.addEventListener('online', change)
    const events = ['pointerdown', 'keydown', 'touchstart', 'input', 'scroll']
    events.forEach(event =>
      document.addEventListener(event, activity, { capture: true, passive: true })
    )
    return () => {
      mounted = false
      pause()
      document.removeEventListener('visibilitychange', change)
      window.removeEventListener('pagehide', pause)
      window.removeEventListener('pageshow', change)
      window.removeEventListener('online', change)
      events.forEach(event => document.removeEventListener(event, activity, true))
    }
  }, [active, execute, invalidate, path, refresh, scopeVersion])
  const balance = result?.key === key ? result.value : null
  return { balance, error: result?.key === key && result.value === null, refresh, resume }
}
