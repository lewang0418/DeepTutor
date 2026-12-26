'use client'

import dynamic from 'next/dynamic'
import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  BookOpen,
  Check,
  CheckCircle2,
  Languages,
  Lightbulb,
  PencilLine,
} from 'lucide-react'
import { schoolSend } from '../api'
import { isApiError } from '@/shared/api/errors'
import {
  field,
  inaccessible,
  panel,
  primary,
  readMath,
  secondary,
  useWords,
  type Draft,
  type Outcome,
  type Task,
  type View,
} from './common'
import { Recognition } from '../rewards/Recognition'
import { LessonFeedback, PreviousWork, Review } from './LessonFeedback'
import { LessonHelp } from './LessonHelp'
import { useLessonDraft } from './useLessonDraft'
import { useLessonTurn } from './useLessonTurn'

const DrawingArea = dynamic(() => import('./DrawingArea').then(mod => mod.DrawingArea))
const SourceViewer = dynamic(() =>
  import('../assignments/SourceViewer').then(mod => mod.SourceViewer)
)

interface Props {
  view: View
  task: Task
  initial: Draft
  pending: boolean
  finish: () => Promise<void>
  advance: () => Promise<void>
  refresh: () => void
  onInvalid: () => void
  discard: () => void
}

export function ExerciseForm({
  view,
  task,
  initial,
  pending,
  finish,
  advance,
  refresh,
  onInvalid,
  discard,
}: Props) {
  const lessonText = useWords()
  const draft = useLessonDraft(view.session_id, initial, onInvalid)
  const turn = useLessonTurn(view.session_id, task.exercise_id, view.help_turn, refresh)
  const [submitted, setSubmitted] = useState<Outcome | null>(null)
  const [priorEdits, setPriorEdits] = useState<Outcome[]>([])
  const [translating, setTranslating] = useState(false)
  const [translationFailed, setTranslationFailed] = useState(false)
  const [english, setEnglish] = useState(task.translated)
  const [drawing, setDrawing] = useState(
    Boolean(initial.response.strokes?.length || initial.response.model)
  )
  const [optional, setOptional] = useState(Boolean(initial.response.reasoning))
  const [book, setBook] = useState(false)
  const [editing, setEditing] = useState(
    Boolean(
      view.last_result && initial.revision > view.last_result.revision && task.first_attempt_id
    )
  )
  const sourceButton = useRef<HTMLButtonElement>(null)
  const passageButton = useRef<HTMLButtonElement>(null)
  const fromPassage = useRef(false)
  const hintButton = useRef<HTMLButtonElement>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  const problem = useRef<HTMLParagraphElement>(null)
  useEffect(() => heading.current?.focus(), [])
  useEffect(() => {
    if (draft.problem) problem.current?.focus()
  }, [draft.problem])
  const result =
    view.last_result && view.last_result.revision > (submitted?.revision ?? -1)
      ? view.last_result
      : (submitted ?? view.last_result)
  const prior = [
    ...new Map(
      [...view.results, ...priorEdits].map(outcome => [outcome.attempt_id, outcome])
    ).values(),
  ].filter(outcome => outcome.attempt_id !== result?.attempt_id)
  const counted = view.results.some(
    outcome => outcome.exercise_id === task.exercise_id && outcome.correct !== null
  )
  const total = result?.total ?? view.total
  const position = Math.min(total, view.completed + (counted ? 0 : 1))
  const needsReason =
    result?.correct === null || (result?.correct && task.reason_required && !result.reasoning)
  const needsCorrection = result?.correct === false
  const stepDown = result?.next_step === 'simpler'
  const answer = draft.answer
  const busy = draft.checking || pending || translating || turn.busy
  const locked = draft.locked || pending
  const canEdit = !result || editing
  const helpOpen = turn.open && canEdit && !book
  const setHelpOpen = turn.setOpen
  useEffect(() => {
    if (!helpOpen) return
    function close(e: KeyboardEvent) {
      if (e.key === 'Escape') {
        setHelpOpen(false)
        requestAnimationFrame(() => hintButton.current?.focus())
      }
    }
    document.addEventListener('keydown', close)
    return () => document.removeEventListener('keydown', close)
  }, [helpOpen, setHelpOpen])
  function revise() {
    setEditing(true)
    turn.setOpen(false)
    requestAnimationFrame(() => heading.current?.focus())
  }
  async function translate() {
    if (!task.english || translating) return
    if (english) {
      setEnglish(false)
      return
    }
    setTranslating(true)
    setTranslationFailed(false)
    try {
      const data = await schoolSend<Task>(
        '/exercises/' + encodeURIComponent(task.exercise_id) + '/translation',
        'POST'
      )
      if (data.english) setEnglish(true)
      else setTranslationFailed(true)
    } catch (error) {
      if (isApiError(error) && error.code === 'TRANSLATION_DISABLED') {
        setTranslationFailed(true)
        refresh()
      } else if (inaccessible(error)) onInvalid()
      else setTranslationFailed(true)
    } finally {
      setTranslating(false)
    }
  }
  function check() {
    const initialId = result?.correction_of ?? result?.attempt_id ?? task.first_attempt_id ?? null
    void draft.check(initialId, confirmed => {
      if (result) setPriorEdits(history => [...history, result])
      setSubmitted(confirmed)
      setEditing(false)
    })
  }
  async function stop() {
    if (!canEdit || (await draft.save())) await finish()
  }
  function closeBook() {
    setBook(false)
    requestAnimationFrame(() => {
      const trigger = fromPassage.current ? passageButton.current : sourceButton.current
      trigger?.focus()
      fromPassage.current = false
    })
  }
  return (
    <div className="@container space-y-4">
      <div className={book ? 'grid items-start gap-4 @3xl:grid-cols-2' : ''}>
        <article
          className={panel + ' min-w-0 space-y-5 p-4 md:p-6 ' + (book ? 'hidden @3xl:block' : '')}
        >
          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2 font-medium">
              <span className="inline-flex items-center gap-2 text-sm">
                <BookOpen size={18} aria-hidden />
                {lessonText('page', { page: task.printed_page })}
              </span>
              <span className="tabular-nums" aria-hidden>
                {position} / {total}
              </span>
              <span className="sr-only">
                {lessonText('number', { current: position, total: total })}
              </span>
            </div>
            <div className="flex gap-1" aria-hidden>
              {Array.from({ length: total }, (_, index) => (
                <span
                  key={index}
                  className={
                    'h-1.5 flex-1 rounded-full ' + (index < position ? 'bg-primary' : 'bg-muted')
                  }
                />
              ))}
            </div>
          </div>
          <div className="space-y-2 break-words">
            {task.simpler && <p className="font-medium">{lessonText('stripPractice')}</p>}
            <h2
              tabIndex={-1}
              ref={heading}
              className="text-xl font-semibold leading-relaxed sm:text-2xl"
              aria-label={readMath(task.question)}
            >
              {task.question}
            </h2>
            {task.english && english && (
              <p lang="en" className="text-lg">
                {task.english}
              </p>
            )}
            {translationFailed && <p role="alert">{lessonText('noEnglish')}</p>}
          </div>
          <div className="flex flex-wrap gap-2">
            {task.english && (
              <button
                type="button"
                className={secondary}
                aria-expanded={english}
                lang={english ? 'fi' : 'en'}
                disabled={translating}
                onClick={translate}
              >
                <Languages size={18} aria-hidden />
                {lessonText(english ? 'hideEnglish' : 'english')}
              </button>
            )}
            <button
              type="button"
              ref={sourceButton}
              className={secondary}
              onClick={() => setBook(!book)}
              aria-expanded={book}
            >
              <BookOpen size={18} aria-hidden />
              {lessonText('showBook')}
            </button>
            {canEdit && (
              <button
                type="button"
                ref={hintButton}
                className={secondary}
                disabled={busy && !turn.open}
                aria-expanded={turn.open}
                onClick={() => {
                  if (turn.open || turn.parts.length) turn.setOpen(!turn.open)
                  else turn.run('hint')
                }}
              >
                <Lightbulb size={18} aria-hidden />
                {lessonText(turn.open ? 'hideHelp' : 'hint')}
              </button>
            )}
          </div>
          {turn.open && !turn.generating && canEdit && (
            <LessonHelp
              turn={turn}
              english={Boolean(english && task.english)}
              busy={busy}
              explain={task.help_available}
              passage={passageButton}
              openPassage={() => {
                fromPassage.current = true
                setBook(true)
              }}
            />
          )}
          {canEdit ? (
            <form
              className="space-y-5"
              onSubmit={event => {
                event.preventDefault()
                if (!busy && draft.status !== 'conflict') check()
              }}
            >
              <fieldset disabled={locked} className="min-w-0 space-y-4">
                {task.options.length ? (
                  <fieldset className="min-w-0">
                    <legend className="mb-2 font-medium">{lessonText('select')}</legend>
                    <div className="flex flex-wrap gap-3">
                      {task.options.map(option => (
                        <label
                          key={option}
                          className={
                            'flex min-h-16 min-w-24 flex-1 cursor-pointer items-center justify-center gap-3 rounded-xl border-2 px-4 py-3 text-xl font-semibold hover:bg-muted ' +
                            (answer.answer === option ? 'border-primary bg-muted' : 'border-border')
                          }
                        >
                          <input
                            type="radio"
                            name="answer"
                            className="size-5 shrink-0 accent-primary focus-visible:outline-2 focus-visible:outline-offset-4"
                            aria-label={readMath(option)}
                            value={option}
                            checked={answer.answer === option}
                            onChange={() => draft.edit({ ...answer, answer: option })}
                          />
                          <span className={option.length < 4 ? 'text-3xl' : ''}>{option}</span>
                        </label>
                      ))}
                    </div>
                  </fieldset>
                ) : (
                  <label className="block space-y-2 font-medium">
                    <span>{lessonText('answer')}</span>
                    <input
                      className={field + ' w-full'}
                      type="text"
                      autoComplete="off"
                      maxLength={240}
                      value={answer.answer}
                      onChange={event => draft.edit({ ...answer, answer: event.target.value })}
                    />
                  </label>
                )}
                {!task.reason_required && !result && !task.first_attempt_id && !optional && (
                  <button type="button" className={secondary} onClick={() => setOptional(true)}>
                    {lessonText('optionalReason')}
                  </button>
                )}
                {(task.reason_required || result || task.first_attempt_id || optional) && (
                  <label className="block space-y-2">
                    <span className="font-medium">{lessonText('explain')}</span>
                    {(result || task.first_attempt_id) && (
                      <span className="block">{lessonText('revisedPrompt')}</span>
                    )}
                    <textarea
                      aria-label={lessonText('explain')}
                      autoComplete="off"
                      className={field + ' block w-full resize-y'}
                      rows={3}
                      maxLength={800}
                      value={answer.reasoning}
                      onChange={event => draft.edit({ ...answer, reasoning: event.target.value })}
                    />
                    <span className="text-sm">{lessonText('explainNote')}</span>
                  </label>
                )}
                <button
                  type="button"
                  className={secondary}
                  aria-expanded={drawing}
                  onClick={() => setDrawing(!drawing)}
                >
                  <PencilLine size={18} aria-hidden />
                  {lessonText(drawing ? 'closeDraw' : 'draw')}
                </button>
                {drawing || answer.strokes?.length || answer.model ? (
                  <div hidden={!drawing}>
                    <DrawingArea answer={answer} onChange={draft.edit} />
                  </div>
                ) : null}
                {!view.save_reasoning && <p>{lessonText('transient')}</p>}
              </fieldset>
              <div
                role="status"
                aria-live="polite"
                className="flex flex-wrap items-center gap-2 text-sm"
              >
                {draft.status === 'saved' && <Check size={17} aria-hidden />}
                {lessonText(draft.status)}
                {draft.status === 'unsaved' && (
                  <button type="button" className={secondary} onClick={draft.save}>
                    {lessonText('retry')}
                  </button>
                )}
                {draft.status === 'conflict' && (
                  <button type="button" className={secondary} onClick={discard}>
                    {lessonText('reload')}
                  </button>
                )}
              </div>
              {draft.problem && (
                <p ref={problem} tabIndex={-1} role="alert" className="rounded-xl bg-muted p-3">
                  {lessonText(draft.problem)}
                </p>
              )}
              <div className="flex flex-wrap-reverse items-center justify-between gap-2">
                <button
                  type="button"
                  disabled={busy || draft.locked}
                  className={secondary}
                  onClick={stop}
                >
                  {lessonText('finish')}
                </button>
                <button
                  type="submit"
                  className={primary}
                  disabled={busy || draft.status === 'conflict'}
                >
                  <CheckCircle2 size={20} aria-hidden />
                  {lessonText(
                    draft.checking ? 'checking' : draft.problem === 'writeError' ? 'retry' : 'check'
                  )}
                </button>
              </div>
            </form>
          ) : (
            <>
              <LessonFeedback result={result} reasonRequired={task.reason_required} />
              <Recognition events={submitted?.events ?? []} objective={view.objective} />
              {result.correction_of && <p className="font-medium">{lessonText('revised')}</p>}
              <Review key={result.attempt_id} result={result} onInvalid={onInvalid} />
              {turn.generating && <p role="status">{lessonText('preparing')}</p>}
              {turn.error === 'generate' && <p role="alert">{lessonText('generationFail')}</p>}
              <div className="flex flex-wrap items-center justify-between gap-3">
                <button
                  type="button"
                  className={
                    position === total && !needsReason && !needsCorrection ? primary : secondary
                  }
                  disabled={busy}
                  onClick={stop}
                >
                  {lessonText('finish')}
                </button>
                {(needsReason || needsCorrection) && (
                  <button
                    type="button"
                    className={stepDown && !needsReason ? secondary : primary}
                    disabled={busy}
                    onClick={revise}
                  >
                    {lessonText(needsCorrection ? 'correctAnswer' : 'explain')}
                  </button>
                )}
                {!needsReason && position < total && (
                  <div className="flex flex-wrap gap-2">
                    {task.generation_available && (
                      <button
                        className={secondary}
                        type="button"
                        disabled={busy}
                        onClick={() => turn.run('generate')}
                      >
                        {lessonText('generation')}
                      </button>
                    )}
                    <button
                      type="button"
                      className={needsCorrection && !stepDown ? secondary : primary}
                      disabled={busy}
                      onClick={advance}
                    >
                      {lessonText('next')}
                      <ArrowRight size={19} aria-hidden />
                    </button>
                  </div>
                )}
              </div>
            </>
          )}
        </article>
        {book && (
          <SourceViewer
            assignmentId={view.assignment_id}
            scopeVersion={view.scope_version}
            pageId={task.page_id}
            onClose={closeBook}
            onUnavailable={onInvalid}
          />
        )}
      </div>
      {!book && <PreviousWork results={prior} onInvalid={onInvalid} />}
    </div>
  )
}
