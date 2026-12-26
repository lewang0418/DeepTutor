'use client'

import { useEffect, useId, useState, type ReactNode } from 'react'
import { useRouter } from 'next/navigation'
import { ArrowRight, Check } from 'lucide-react'
import { scopedUrl } from '@/lib/workspace-scope'
import { schoolGet, schoolSend } from '../api'
import { useSchoolSession } from '../SchoolAccess'
import { useLearningTime } from '../assignments/useLearningTime'
import { primary, secondary, useWords, type ObjectiveStatus, type Start, type View } from './common'

function lessonPath(sessionId: string) {
  return `/school/learn/${encodeURIComponent(sessionId)}`
}

interface Props {
  assignmentId: string
  objectiveId?: string
  kind?: Start['kind']
  resume?: boolean
  subtle?: boolean
  describedBy?: string
}

export type LessonAction = 'ongoing' | 'new' | null

export interface LessonPriority {
  highlight?: boolean
  onAction?: (id: string, action: LessonAction) => void
}

export function StartLesson({
  assignmentId,
  objectiveId,
  kind = 'normal',
  resume = false,
  subtle = false,
  describedBy,
}: Props) {
  const router = useRouter()
  const lessonText = useWords()
  const [state, setState] = useState<'ready' | 'pending' | 'failed'>('ready')
  async function begin() {
    setState('pending')
    try {
      const session = await schoolSend<View>(
        '/assignments/' + encodeURIComponent(assignmentId) + '/sessions',
        'POST',
        { kind, objective_id: objectiveId } satisfies Start
      )
      router.push(scopedUrl(lessonPath(session.session_id)))
    } catch {
      setState('failed')
    }
  }
  return (
    <div>
      <button
        className={subtle ? secondary : primary}
        aria-describedby={describedBy}
        type="button"
        disabled={state === 'pending'}
        onClick={begin}
      >
        {lessonText(
          state === 'pending'
            ? 'loading'
            : state === 'failed'
              ? 'retry'
              : resume
                ? 'resume'
                : kind === 'normal'
                  ? 'start'
                  : kind
        )}
        <ArrowRight size={19} aria-hidden />
      </button>
      {state === 'failed' && <p role="alert">{lessonText('unavailable')}</p>}
    </div>
  )
}

export function StartLessons({
  assignmentId,
  context,
  highlight = true,
  onAction,
  children,
}: LessonPriority & {
  assignmentId: string
  context?: string
  children?: ReactNode
}) {
  const descriptionId = useId()
  const describe = (index: number) =>
    [context && descriptionId, descriptionId + '-' + index].filter(Boolean).join(' ')
  const lessonText = useWords()
  const access = useSchoolSession()
  const today = access.status === 'ready' ? access.today : undefined
  const [iteration, setIteration] = useState(0)
  const [data, setData] = useState<ObjectiveStatus[] | null>()
  const next =
    data?.find(item => item.status === 'ongoing') ?? data?.find(item => item.status === 'new')
  const action: LessonAction = next?.status === 'ongoing' ? 'ongoing' : next ? 'new' : null
  useEffect(() => {
    onAction?.(assignmentId, action)
  }, [onAction, assignmentId, action])
  useEffect(() => {
    const controller = new AbortController()
    void schoolGet<ObjectiveStatus[]>(
      '/assignments/' + encodeURIComponent(assignmentId) + '/sessions',
      controller.signal
    )
      .then(items => {
        if (!controller.signal.aborted) setData(items)
      })
      .catch(() => {
        if (!controller.signal.aborted) setData(null)
      })
    return () => controller.abort()
  }, [iteration, assignmentId, today])
  if (data === undefined)
    return (
      <>
        {children}
        <p role="status">{lessonText('loading')}</p>
      </>
    )
  if (!data?.length)
    return (
      <>
        {children}
        <div role="alert">
          {lessonText('unavailable')}{' '}
          <button type="button" className={secondary} onClick={() => setIteration(n => n + 1)}>
            {lessonText('retry')}
          </button>
        </div>
      </>
    )
  if (data[0].status === 'limit')
    return (
      <>
        {children}
        <TimeStop
          status={data[0]}
          assignmentId={assignmentId}
          onResume={() => setIteration(n => n + 1)}
        />
      </>
    )
  return (
    <>
      {context && (
        <span hidden id={descriptionId}>
          {context} ·
        </span>
      )}
      <ul className="divide-y divide-border">
        {data.map((item, index) => (
          <li
            key={item.objective_id}
            className="flex flex-wrap items-center justify-between gap-3 py-3"
          >
            <div className="min-w-0 flex-1">
              <p id={descriptionId + '-' + index}>{item.objective}</p>
              <span className="text-sm text-muted-foreground">
                {item.completed} / {item.total}
              </span>
            </div>
            {item.status === 'completed' && item.session_id ? (
              <a
                className={secondary}
                href={lessonPath(item.session_id)}
                aria-describedby={describe(index)}
              >
                <Check size={19} aria-hidden />
                {lessonText('finished')}
              </a>
            ) : (
              <StartLesson
                assignmentId={assignmentId}
                objectiveId={item.objective_id}
                resume={item.status === 'ongoing'}
                subtle={!highlight || item !== next}
                describedBy={describe(index)}
              />
            )}
          </li>
        ))}
      </ul>
    </>
  )
}

function TimeStop({
  assignmentId,
  status,
  onResume,
}: {
  assignmentId: string
  status: ObjectiveStatus
  onResume: () => void
}) {
  const lessonText = useWords()
  const clock = useLearningTime(assignmentId, status.scope_version, false)
  return (
    <div>
      <p>{lessonText('timeStop')}</p>
      {status.can_continue && (
        <button
          className={secondary}
          type="button"
          onClick={() => void clock.resume().then(onResume).catch(onResume)}
        >
          {lessonText('extra')}
        </button>
      )}
      {clock.error && <p role="alert">{lessonText('balanceError')}</p>}
    </div>
  )
}
