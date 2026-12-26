import { requestJson } from '@/shared/api/client'

// Cookies are shared across tabs. Bind requests to the identity that opened
// these controls so a later account switch cannot silently change the actor.
let principal: string | undefined

export function bindSchoolPrincipal(id: string | undefined) {
  principal = id
  return () => {
    if (principal === id) principal = undefined
  }
}

export function schoolHeaders(): Record<string, string> {
  return principal ? { 'X-School-Principal': principal } : {}
}

export function schoolGet<T>(path: string, signal?: AbortSignal): Promise<T> {
  return requestJson<T>(`/api/school${path}`, {
    signal,
    cache: 'no-store',
    headers: schoolHeaders(),
  })
}

export function schoolSend<T>(
  path: string,
  method: 'PUT' | 'POST' | 'PATCH' | 'DELETE',
  body?: unknown,
  signal?: AbortSignal
): Promise<T> {
  return requestJson<T>(`/api/school${path}`, {
    method,
    headers: { 'Content-Type': 'application/json', ...schoolHeaders() },
    cache: 'no-store',
    body: JSON.stringify(body),
    signal,
  })
}
