'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useCallback, useEffect, useRef, useState } from 'react'
import { ArrowLeft, BookOpenCheck, Clock3 } from 'lucide-react'
import { schoolGet, schoolSend } from '../api'
import { isApiError } from '@/shared/api/errors'
import { useLearningTime } from '../assignments/useLearningTime'
import { useSchoolSession } from '../SchoolAccess'
import { AwardSummary } from '../rewards/Achievements'
import { ExerciseForm } from './ExerciseForm'
import { PreviousWork } from './LessonFeedback'
import { inaccessible, panel, primary, secondary, useWords, type Time, type View } from './common'

export function ExerciseWorkspace({ sessionId }: { sessionId: string }) {
  const lessonText = useWords()
  const access = useSchoolSession()
  const today = access.status === 'ready' ? access.today : undefined
  const [savedView, setView] = useState<View | null>()
  const assigned =
    savedView && today?.assignments.find(entry => entry.assignment_id === savedView.assignment_id)
  const view =
    savedView && today && (!assigned || assigned.scope_version !== savedView.scope_version)
      ? null
      : savedView
  const [reload, setReload] = useState(0)
  const [offline, setOffline] = useState(false)
  const active = useRef<AbortController | null>(null)
  const path = '/sessions/' + encodeURIComponent(sessionId)
  const refresh = useCallback(async () => {
    active.current?.abort()
    const request = new AbortController()
    active.current = request
    return schoolGet<View>(path, request.signal)
      .then(data => {
        if (!request.signal.aborted) {
          setView(data)
          setOffline(false)
        }
      })
      .catch(error => {
        if (request.signal.aborted) return
        if (inaccessible(error)) setView(null)
        else {
          setView(previous => previous ?? null)
          setOffline(true)
        }
      })
  }, [path])
  const invalidate = useCallback(() => {
    setView(undefined)
    void refresh()
  }, [refresh])
  const replace = useCallback((data: View) => {
    active.current?.abort()
    setView(data)
    setOffline(false)
  }, [])
  useEffect(() => {
    function visible() {
      if (!document.hidden) void refresh()
    }
    function restore() {
      setView(undefined)
      void refresh()
    }
    void refresh()
    window.addEventListener('focus', visible)
    window.addEventListener('online', visible)
    window.addEventListener('pageshow', restore)
    document.addEventListener('visibilitychange', visible)
    return () => {
      active.current?.abort()
      window.removeEventListener('focus', visible)
      window.removeEventListener('online', visible)
      window.removeEventListener('pageshow', restore)
      document.removeEventListener('visibilitychange', visible)
    }
  }, [refresh, today])

  return (
    <section lang="fi" className="mx-auto w-full max-w-5xl space-y-4 p-4 text-foreground md:p-8">
      {view === undefined ? (
        <p role="status">{lessonText('loading')}</p>
      ) : !view ? (
        <div className={panel + ' space-y-4 p-5'}>
          <p role="alert">{lessonText('unavailable')}</p>
          <div className="flex flex-wrap gap-3">
            <Link className={primary} href="/school/today">
              <ArrowLeft size={18} aria-hidden />
              {lessonText('today')}
            </Link>
            <button type="button" className={secondary} onClick={refresh}>
              {lessonText('retry')}
            </button>
          </div>
        </div>
      ) : (
        <Lesson
          view={view}
          refresh={refresh}
          invalidate={invalidate}
          replace={replace}
          reload={reload}
          discard={() => {
            setReload(i => i + 1)
            invalidate()
          }}
        />
      )}
      {view && offline && <p role="status">{lessonText('unsaved')}</p>}
    </section>
  )
}

interface LessonProps {
  view: View
  refresh: () => Promise<void>
  invalidate: () => void
  replace: (view: View) => void
  reload: number
  discard: () => void
}

function Lesson({ view, refresh, invalidate, replace, reload, discard }: LessonProps) {
  const lessonText = useWords()
  const clock = useLearningTime(view.assignment_id, view.scope_version, view.status === 'active')
  const [actionError, setActionError] = useState<'unavailable' | 'noVariant' | null>(null)
  const [pending, setPending] = useState(false)
  const balance = view.status === 'active' ? (clock.balance ?? view.balance) : view.balance
  const stopped = balance.stopped || view.status === 'limit'
  const exercise = view.exercise
  const router = useRouter()
  const path = '/sessions/' + encodeURIComponent(view.session_id)
  useEffect(() => {
    if (clock.error || (balance.stopped && view.status === 'active')) void refresh()
  }, [clock.error, balance.stopped, view.status, refresh])

  async function act(run: () => Promise<void>) {
    if (pending) return
    setPending(true)
    setActionError(null)
    try {
      await run()
    } catch (error) {
      if (inaccessible(error)) invalidate()
      else
        setActionError(
          isApiError(error) && error.code === 'PRACTICE_VARIANT_UNAVAILABLE'
            ? 'noVariant'
            : 'unavailable'
        )
    } finally {
      setPending(false)
    }
  }
  async function finish() {
    return act(async () => {
      const next = await schoolSend<View>(path + '/complete', 'POST')
      if (stopped || next.status === 'limit') router.push('/school/today')
      else replace(next)
    })
  }
  async function advance() {
    return act(async () => {
      replace(
        await schoolSend<View>(path + '/advance', 'POST', { exercise_id: exercise?.exercise_id })
      )
    })
  }
  async function resume() {
    return act(async () => {
      if (stopped) await clock.resume()
      replace(await schoolSend<View>(path + '/resume', 'POST'))
    })
  }
  return (
    <>
      <header className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          {!stopped && (
            <Link
              href="/school/today"
              className="inline-flex min-h-11 items-center gap-2 rounded-lg py-2 font-medium hover:underline focus-visible:outline-2"
            >
              <ArrowLeft aria-hidden size={19} />
              {lessonText('today')}
            </Link>
          )}
          <TimeLeft balance={balance} />
        </div>
        <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">
          {lessonText('subject')}
        </h1>
        <p className="break-words text-base">{view.objective}</p>
      </header>
      {(actionError || clock.error) && (
        <div
          className={panel + ' flex flex-wrap items-center justify-between gap-2 p-4'}
          role="alert"
        >
          <p>{lessonText(clock.error ? 'balanceError' : (actionError ?? 'unavailable'))}</p>
          {actionError === 'noVariant' && !clock.error && !stopped && view.save_progress && (
            <Link href="/school/practice" className={primary}>
              {lessonText('practice')}
            </Link>
          )}
          <button
            type="button"
            className={secondary}
            onClick={() => {
              setActionError(null)
              void clock.refresh()
              void refresh()
            }}
          >
            {lessonText('retry')}
          </button>
        </div>
      )}
      {!stopped && view.status === 'active' && exercise && view.draft ? (
        <ExerciseForm
          key={
            exercise.exercise_id +
            '-' +
            reload +
            '-' +
            String(view.save_reasoning) +
            '-' +
            String(view.save_progress)
          }
          view={view}
          task={exercise}
          initial={view.draft}
          pending={pending || clock.error}
          finish={finish}
          advance={advance}
          refresh={refresh}
          onInvalid={invalidate}
          discard={discard}
        />
      ) : (
        <>
          <Summary view={view} stopped={stopped} />
          <div className="flex flex-wrap gap-3">
            {((!stopped && view.status === 'summary') || (stopped && balance.can_continue)) && (
              <button type="button" className={primary} onClick={resume} disabled={pending}>
                {lessonText(stopped ? 'extra' : 'resume')}
              </button>
            )}
            {stopped ? (
              <button
                type="button"
                className={balance.can_continue ? secondary : primary}
                disabled={pending}
                onClick={finish}
              >
                {lessonText('finish')}
              </button>
            ) : (
              <Link
                href="/school/today"
                className={view.status === 'completed' ? primary : secondary}
              >
                {lessonText('today')}
              </Link>
            )}
          </div>
          {view.save_progress && <AwardSummary objectiveId={view.objective_id} />}
          {!stopped && (
            <PreviousWork
              key={String(view.save_reasoning) + '-' + String(view.save_progress)}
              results={view.results}
              onInvalid={invalidate}
            />
          )}
        </>
      )}
    </>
  )
}

function TimeLeft({ balance }: { balance: Time }) {
  const lessonText = useWords()
  if (balance.stopped) return null
  return (
    <p className="flex items-center gap-2 text-sm font-medium tabular-nums">
      <Clock3 size={18} aria-hidden />
      {balance.remaining_seconds === null
        ? lessonText('flexible')
        : lessonText('time', { minutes: Math.ceil(balance.remaining_seconds / 60) })}
    </p>
  )
}

function Summary({ view, stopped }: { view: View; stopped: boolean }) {
  const lessonText = useWords()
  const title = useRef<HTMLHeadingElement>(null)
  useEffect(() => title.current?.focus(), [])
  const remaining = view.total - view.completed
  return (
    <div className={panel + ' space-y-4 p-5 md:p-7'}>
      <BookOpenCheck aria-hidden className="text-primary" size={32} />
      <h2 className="text-2xl font-semibold" tabIndex={-1} ref={title}>
        {lessonText(stopped ? 'timeStop' : 'summary')}
      </h2>
      <div role="status" className="space-y-1 text-lg">
        <p>
          {lessonText(view.completed === 1 ? 'completeOne' : 'completeMany', {
            count: view.completed,
          })}
        </p>
        <p>
          {remaining
            ? lessonText(remaining === 1 ? 'leftOne' : 'leftMany', { count: remaining })
            : lessonText('allDone')}
        </p>
      </div>
      <p>{lessonText(remaining ? 'savedPlace' : 'completedNote')}</p>
    </div>
  )
}
