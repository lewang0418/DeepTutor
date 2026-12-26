'use client'

import dynamic from 'next/dynamic'
import { useEffect, useRef, useState } from 'react'
import { BookOpenCheck, CircleCheck, Lightbulb } from 'lucide-react'
import { schoolGet } from '../api'
import { MathText } from '../MathText'
import { inaccessible, panel, secondary, useWords, type Outcome, type Work } from './common'

const SubmittedDrawing = dynamic(() => import('./DrawingArea').then(mod => mod.SubmittedDrawing))

export function LessonFeedback({
  result,
  reasonRequired,
}: {
  result: Outcome
  reasonRequired: boolean
}) {
  const lessonText = useWords()
  const ref = useRef<HTMLHeadingElement>(null)
  const success = result.correct && (!reasonRequired || result.reasoning)
  const Icon = success ? CircleCheck : Lightbulb
  useEffect(() => ref.current?.focus(), [result.attempt_id])
  return (
    <section className="space-y-2 rounded-xl bg-muted p-4" aria-live="polite">
      <h3 ref={ref} tabIndex={-1} className="flex items-center gap-2 text-lg font-semibold">
        <Icon aria-hidden size={22} />
        {lessonText(success ? 'answerOK' : result.correct === false ? 'tryAgain' : 'unclear')}
      </h3>
      {success && result.reasoning && <p>{lessonText('reasoningOK')}</p>}
      <p>
        <MathText value={result.feedback} />
      </p>
      {result.assisted && <p className="text-sm">{lessonText('assisted')}</p>}
      {result.next_step && (
        <p className="font-medium">
          {lessonText(
            result.next_step === 'simpler'
              ? 'nextSimple'
              : result.next_step === 'return'
                ? 'nextStandard'
                : 'nextFresh'
          )}
        </p>
      )}
    </section>
  )
}

export function PreviousWork({
  results,
  onInvalid,
}: {
  results: readonly Outcome[]
  onInvalid: () => void
}) {
  const lessonText = useWords()
  if (!results.length) return null
  return (
    <details className={panel + ' p-4'}>
      <summary className="min-h-11 cursor-pointer py-3 font-medium">
        <BookOpenCheck className="mr-2 inline" aria-hidden size={20} />
        {lessonText('previous')}
      </summary>
      <ol className="divide-y divide-border">
        {results.map((result, index) => (
          <li key={result.attempt_id} className="space-y-2 py-3">
            <p>
              {index + 1}. {lessonText(result.correction_of ? 'revised' : 'first')}
            </p>
            <Review result={result} onInvalid={onInvalid} />
          </li>
        ))}
      </ol>
    </details>
  )
}

export function Review({ result, onInvalid }: { result: Outcome; onInvalid: () => void }) {
  const lessonText = useWords()
  const [work, setWork] = useState<Work | null>(null)
  const [loading, setLoading] = useState(false)
  const [failed, setFailed] = useState(false)
  async function show() {
    if (work) {
      setWork(null)
      return
    }
    setLoading(true)
    setFailed(false)
    try {
      setWork(await schoolGet<Work>('/attempts/' + encodeURIComponent(result.attempt_id) + '/work'))
    } catch (error) {
      if (inaccessible(error)) onInvalid()
      else setFailed(true)
    } finally {
      setLoading(false)
    }
  }
  return (
    <div className="space-y-3">
      <button
        className={secondary}
        disabled={loading}
        type="button"
        onClick={show}
        aria-expanded={Boolean(work)}
      >
        {lessonText(work ? 'closeReview' : loading ? 'loading' : 'review')}
      </button>
      {failed && <p role="alert">{lessonText('unavailable')}</p>}
      {work && (
        <div className="space-y-3 break-words">
          <p>{lessonText('page', { page: work.printed_page })}</p>
          <p className="font-medium">
            <MathText value={work.question} />
          </p>
          <p>
            <MathText value={work.answer.answer} />
          </p>
          {work.answer.reasoning && (
            <p className="whitespace-pre-wrap">
              <MathText value={work.answer.reasoning} />
            </p>
          )}
          {work.answer.strokes?.length || work.answer.model ? (
            <SubmittedDrawing value={work.answer} />
          ) : null}
          <p>
            <MathText value={work.outcome.feedback} />
          </p>
        </div>
      )}
    </div>
  )
}
