'use client'

import { useEffect, useState, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { schoolGet } from '../api'

type Props<T> = {
  path: string
  children: (data: T, refresh: () => void) => ReactNode
}

export function Resource<T>({ path, children }: Props<T>) {
  const { t: label } = useTranslation('school-family')
  const [version, setVersion] = useState(0)
  const [result, setResult] = useState<{ path: string; version: number; data?: T }>()
  function refresh() {
    setVersion(v => v + 1)
  }
  useEffect(() => {
    const controller = new AbortController()
    void schoolGet<T>(path, controller.signal)
      .then(data => {
        if (!controller.signal.aborted) setResult({ path, version, data })
      })
      .catch(() => {
        if (!controller.signal.aborted) setResult({ path, version })
      })
    return () => controller.abort()
  }, [path, version])
  if (!result || result.path !== path || result.version !== version)
    return <p role="status">{label('loading')}</p>
  if (result.data === undefined)
    return (
      <div role="alert">
        {label('failed')}{' '}
        <button type="button" className="school-action" onClick={refresh}>
          {label('retry')}
        </button>
      </div>
    )
  return children(result.data, refresh)
}
