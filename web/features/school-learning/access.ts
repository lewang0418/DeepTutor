import type { components } from '@/contracts/generated/api'
import type { ModuleStatus } from '@/hooks/useModules'
import type { AuthStatus } from '@/lib/auth'
import { requestJson } from '@/shared/api/client'

export function mayLoadToday(auth: AuthStatus | null, modules: ModuleStatus[]) {
  return Boolean(
    auth?.enabled &&
    auth.authenticated &&
    auth.role === 'user' &&
    auth.preset === 'learner' &&
    modules.some(m => m.id === 'school-learning' && m.installed && m.enabled)
  )
}

export async function loadToday(signal: AbortSignal, principal: string) {
  const today = await requestJson<components['schemas']['SchoolToday']>('/api/school/me/today', {
    cache: 'no-store',
    headers: { 'X-School-Principal': principal },
    signal,
  })
  return Array.isArray(today?.assignments) ? today : null
}
