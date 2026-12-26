'use client'

import { useEffect, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import Image from 'next/image'
import { ChevronLeft } from 'lucide-react'
import { apiFetch } from '@/shared/api/client'
import { schoolHeaders } from '../api'
import { MathText } from '../MathText'

type Props = {
  assignmentId: string
  scopeVersion: number
  pageId: string
  onClose: () => void
  onUnavailable?: () => void
}

type Result = { path: string; url?: string; printed?: number; text?: string }

export function SourceViewer({
  assignmentId,
  scopeVersion,
  pageId,
  onClose,
  onUnavailable,
}: Props) {
  const { t: label } = useTranslation('school-assignments', { lng: 'fi' })
  const [result, setResult] = useState<Result>()
  const [showText, setShowText] = useState(false)
  const [retry, setRetry] = useState(0)
  const back = useRef<HTMLButtonElement>(null)
  const unavailable = useRef(onUnavailable)
  const assignment = '/api/school/assignments/' + encodeURIComponent(assignmentId)
  const query = '?scope_version=' + scopeVersion
  const path = assignment + '/pages/' + encodeURIComponent(pageId) + '/source' + query
  useEffect(() => {
    unavailable.current = onUnavailable
  }, [onUnavailable])
  useEffect(() => {
    const origin = document.activeElement
    back.current?.focus()
    return () => {
      if (origin instanceof HTMLElement && origin.isConnected) origin.focus({ preventScroll: true })
    }
  }, [])
  useEffect(() => {
    let controller: AbortController | undefined
    let url: string | undefined
    let timer: number | undefined
    function clear() {
      controller?.abort()
      window.clearTimeout(timer)
      if (url) URL.revokeObjectURL(url)
      url = undefined
    }
    function reload() {
      clear()
      setResult(undefined)
      if (!document.hidden) void request(false)
    }
    async function request(validate: boolean) {
      controller = new AbortController()
      const { signal } = controller
      let denied = false
      try {
        const response = await apiFetch(validate ? assignment + '/time' + query : path, {
          cache: 'no-store',
          headers: {
            ...schoolHeaders(),
            ...(!validate && showText ? { Accept: 'text/plain' } : {}),
          },
          signal,
        })
        denied = [401, 403, 404, 409].includes(response.status)
        if (!response.ok) throw new Error()
        if (!validate) {
          const printed = Number(response.headers.get('X-School-Printed'))
          if (!Number.isInteger(printed) || printed < 1) throw new Error()
          const format = response.headers.get('Content-Type')?.split(';')[0]
          if (showText) {
            if (format !== 'text/plain') throw new Error()
            const text = await response.text()
            if (signal.aborted) return
            if (!text.trim()) throw new Error()
            setResult({ path, printed, text })
          } else {
            if (format !== 'image/png') throw new Error()
            const image = await response.blob()
            if (signal.aborted) return
            url = URL.createObjectURL(image)
            setResult({ path, url, printed })
          }
        }
        if (!signal.aborted) timer = window.setTimeout(() => void request(true), 5000)
      } catch {
        if (signal.aborted) return
        clear()
        setResult({ path })
        if (denied) unavailable.current?.()
      }
    }
    if (!document.hidden) void request(false)
    document.addEventListener('visibilitychange', reload)
    const events = ['focus', 'online', 'pageshow', 'popstate']
    events.forEach(event => window.addEventListener(event, reload))
    return () => {
      clear()
      document.removeEventListener('visibilitychange', reload)
      events.forEach(event => window.removeEventListener(event, reload))
    }
  }, [assignment, path, query, retry, showText])
  const active = result?.path === path ? result : undefined
  return (
    <section
      className="min-w-0 space-y-3 rounded-2xl border border-border bg-card p-3"
      lang="fi"
      aria-label={label('source')}
      onKeyDown={event => {
        if (event.key === 'Escape') {
          event.preventDefault()
          onClose()
        }
      }}
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <button ref={back} type="button" className="school-action" onClick={onClose}>
          <ChevronLeft size={18} aria-hidden />
          {label('closeSource')}
        </button>
        <button
          type="button"
          className="school-action"
          onClick={() => {
            setResult(undefined)
            setShowText(current => !current)
          }}
        >
          {label(showText ? 'showPicture' : 'showText')}
        </button>
        {active?.printed && (
          <h3 className="font-semibold">{label('printed', { n: active.printed })}</h3>
        )}
      </div>
      {!active ? (
        <p role="status">{label('loading')}</p>
      ) : active.url || active.text ? (
        <div
          role="region"
          aria-label={label('scrollPage', { n: active.printed })}
          tabIndex={0}
          className="max-h-[70dvh] overflow-auto rounded-xl bg-muted focus-visible:outline-2 focus-visible:outline-offset-2"
        >
          {active.text ? (
            <p className="whitespace-pre-wrap [overflow-wrap:anywhere] p-4">
              <MathText value={active.text} />
            </p>
          ) : (
            active.url && (
              <Image
                src={active.url}
                alt={label('original', { n: active.printed })}
                unoptimized
                width={1200}
                height={1800}
                className="h-auto w-full"
                onError={() => setResult({ path })}
              />
            )
          )}
        </div>
      ) : (
        <div role="alert" className="space-y-2">
          <p>{label('sourceUnavailable')}</p>
          <button
            type="button"
            className="school-action"
            onClick={() => {
              setResult(undefined)
              setRetry(v => v + 1)
            }}
          >
            {label('retry')}
          </button>
        </div>
      )}
    </section>
  )
}
