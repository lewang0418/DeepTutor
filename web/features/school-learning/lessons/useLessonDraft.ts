import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { randomUuid } from '@/lib/random-uuid'
import { isApiError } from '@/shared/api/errors'
import { schoolSend } from '../api'
import { useSchoolSession } from '../SchoolAccess'
import { inaccessible, type Answer, type Draft, type Outcome, type Submission } from './common'

type Confirmation = 'saved' | 'saving' | 'unsaved' | 'conflict'
type Problem = 'required' | 'reasonRequired' | 'writeError'

/** One revision writer per mounted exercise. Never put school work in browser storage. */
export function useLessonDraft(sessionId: string, initial: Draft, onInvalid: () => void) {
  const [answer, setAnswer] = useState(initial.response)
  const [status, setStatus] = useState<Confirmation>('saved')
  const [checking, setChecking] = useState(false)
  const [problem, setProblem] = useState<Problem | null>(null)
  const revision = useRef(initial.revision)
  const pending = useRef<Answer | null>(null)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const saving = useRef<Promise<boolean> | null>(null)
  const submission = useRef<Submission | null>(null)
  const controller = useRef<AbortController | null>(null)
  const conflict = useRef(false)
  const session = useSchoolSession()
  const today = session.status === 'ready' ? session.today : undefined
  const awaitingAccess =
    session.status === 'ready' && Boolean(session.concealed || session.reconnecting)
  const paused = useRef(awaitingAccess)
  useLayoutEffect(() => {
    paused.current = awaitingAccess
  }, [awaitingAccess])

  const save = useCallback(async (): Promise<boolean> => {
    if (saving.current) return saving.current
    if (!controller.current || conflict.current) return false
    if (paused.current) {
      if (pending.current) setStatus('unsaved')
      return false
    }
    const signal = controller.current.signal
    const commit = async () => {
      try {
        while (pending.current && !signal.aborted) {
          if (paused.current) {
            setStatus('unsaved')
            return false
          }
          const response = pending.current
          setStatus('saving')
          const saved = await schoolSend<Draft>(
            '/sessions/' + encodeURIComponent(sessionId) + '/draft',
            'PUT',
            {
              exercise_id: initial.exercise_id,
              revision: revision.current,
              response,
            } satisfies Draft,
            signal
          )
          if (signal.aborted) return false
          revision.current = saved.revision
          // An edit during this save stays queued against the returned revision.
          if (response === pending.current) pending.current = null
        }
        if (!signal.aborted) setStatus('saved')
        return !signal.aborted
      } catch (error) {
        if (!signal.aborted) {
          if (inaccessible(error)) onInvalid()
          else if (isApiError(error) && error.status === 409) {
            conflict.current = true
            setStatus('conflict')
          } else setStatus('unsaved')
        }
        return false
      }
    }
    const job = commit()
    saving.current = job
    try {
      return await job
    } finally {
      if (saving.current === job) saving.current = null
    }
  }, [initial.exercise_id, sessionId, onInvalid])

  useEffect(() => {
    const active = new AbortController()
    controller.current = active
    return () => {
      active.abort()
      if (timer.current) clearTimeout(timer.current)
    }
  }, [save])

  useEffect(() => {
    // The browser's online event alone cannot confirm the same learner
    // and scope. Wait for SchoolAccess to refresh the assignment list.
    function reconnect() {
      if (pending.current) void save()
    }
    if (today) {
      if (!paused.current) reconnect()
      return
    }
    window.addEventListener('online', reconnect)
    return () => window.removeEventListener('online', reconnect)
  }, [save, today])

  function edit(value: Answer) {
    if (submission.current || conflict.current) return
    pending.current = value
    setAnswer(value)
    setProblem(null)
    setStatus('saving')
    if (timer.current) clearTimeout(timer.current)
    timer.current = setTimeout(() => void save(), 380)
  }

  async function check(correctionOf: string | null, receive: (result: Outcome) => void) {
    const signal = controller.current?.signal
    if (checking || !signal || conflict.current) return
    if (!answer.answer.trim() && !answer.strokes?.length) {
      setProblem('required')
      return
    }
    setChecking(true)
    setProblem(null)
    if (timer.current) clearTimeout(timer.current)
    try {
      if (!(await save())) return
      // Only clear this identity on a definitive rejection or a confirmed result.
      submission.current ??= {
        submission_id: randomUuid(),
        revision: revision.current,
        response: answer,
        correction_of: correctionOf,
      }
      const result = await schoolSend<Outcome>(
        '/exercises/' + encodeURIComponent(initial.exercise_id) + '/attempts',
        'POST',
        submission.current,
        signal
      )
      if (!signal.aborted) {
        revision.current = result.revision
        submission.current = null
        receive(result)
      }
    } catch (error) {
      if (signal.aborted) return
      if (inaccessible(error)) onInvalid()
      else if (isApiError(error) && error.status === 422) {
        submission.current = null
        setProblem(error.code === 'REASONING_REQUIRED' ? 'reasonRequired' : 'required')
      } else if (isApiError(error) && error.status === 409) {
        conflict.current = true
        setStatus('conflict')
      } else setProblem('writeError')
    } finally {
      if (!signal.aborted) setChecking(false)
    }
  }

  return {
    answer,
    edit,
    save,
    check,
    status,
    checking,
    problem,
    locked: checking || problem === 'writeError' || status === 'conflict',
  }
}
