import { requestJson } from '@/shared/api/client'

export function schoolGet<T>(path: string, signal?: AbortSignal): Promise<T> {
  return requestJson<T>(`/api/school${path}`, { signal, cache: 'no-store' })
}

export function schoolSend<T>(
  path: string,
  method: 'PUT' | 'POST' | 'PATCH' | 'DELETE',
  body?: unknown,
  signal?: AbortSignal
): Promise<T> {
  return requestJson<T>(`/api/school${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },
    cache: 'no-store',
    body: JSON.stringify(body),
    signal,
  })
}
