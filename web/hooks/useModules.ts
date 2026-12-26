'use client'

import { useEffect, useState } from 'react'
import { apiFetch, apiUrl } from '@/lib/api'

export interface ModuleStatus {
  id: string
  installed: boolean
  enabled: boolean
  ready: boolean | null
  navigation: string[]
  issues: string[]
}

export function moduleRouteAvailable(path: string, modules: ModuleStatus[]): boolean {
  const owners = modules.filter(module => module.navigation.some(
    prefix => path === prefix || path.startsWith(`${prefix}/`)
  ))
  return owners.length === 0 || owners.every(module => module.installed && module.enabled)
}

// One deployment inventory request serves the sidebar, route gate and runtimes.
// A focus/retry refresh observes a server restarted with a different selection.
let pending: Promise<ModuleStatus[]> | null = null
function readModules() {
  if (!pending) {
    pending = apiFetch(apiUrl('/api/modules'))
      .then(async response => {
        if (!response.ok) throw new Error('Module inventory unavailable')
        const result = await response.json() as { modules: ModuleStatus[] }
        return result.modules
      })
  }
  return pending
}

// A retry in one consumer must also recover the other mounted gates.
const subscribers = new Set<() => void>()
function reload() {
  pending = null
  subscribers.forEach(refresh => refresh())
}

// A focus refresh is optional. Replacing a loaded inventory with an offline
// error would unmount any active form, including its unsaved draft.
function refreshOnFocus() {
  if (!navigator.onLine) {
    window.addEventListener('online', reload, { once: true })
    return
  }
  window.removeEventListener('online', reload)
  reload()
}

export function useModules() {
  const [modules, setModules] = useState<ModuleStatus[] | null>(null)
  const [error, setError] = useState(false)
  const [revision, setRevision] = useState(0)
  useEffect(() => {
    const refresh = () => setRevision(value => value + 1)
    subscribers.add(refresh)
    window.addEventListener('focus', refreshOnFocus)
    return () => {
      subscribers.delete(refresh)
      if (!subscribers.size) {
        window.removeEventListener('focus', refreshOnFocus)
        window.removeEventListener('online', reload)
      }
    }
  }, [])
  useEffect(() => {
    let active = true
    void readModules()
      .then(result => {
        if (!active) return
        setModules(result)
        setError(false)
      })
      .catch(() => { if (active) setError(true) })
    return () => { active = false }
  }, [revision])
  return { modules, error, reload, available: (path: string) => modules !== null && moduleRouteAvailable(path, modules) }
}
