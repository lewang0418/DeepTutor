'use client'

import { useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import type {
  SchemaSchoolBookReview as Book,
  SchemaSchoolChild as Child,
  SchemaAssignmentLibrary as Library,
  SchemaAssignmentPlan as Plan,
  SchemaAssignmentGoal as Goal,
  SchemaAssignmentDetails as Assignment,
  SchemaAssignmentSelection as Selection,
  SchemaTimePolicy as Policy,
  SchemaNewAssignment as New,
  SchemaEditAssignment as Edit,
  SchemaReviewAssignment as Review,
  SchemaConfirmAssignment as Confirm,
} from '@/contracts/generated/api'
import { randomUuid } from '@/lib/random-uuid'
import { isApiError } from '@/shared/api/errors'
import { schoolSend } from '../api'
import { field } from '../textbooks/NewBook'
import { MaterialPicker } from './MaterialPicker'
import { selectedMaterial, printSelection } from './selection'
import { AssignmentFacts, PrintedReferences } from './AssignmentFacts'

type Props = {
  student: Child
  review: Book
  library: Library
  current?: Assignment
  onSaved: (item: Assignment) => void
  onDone: (item: Assignment) => void
  onCancel: () => void
  onReload: () => void
}

function minutesValid(value: string) {
  return /^[1-9]\d{0,2}$/.test(value) && Number(value) <= 240
}

export function AssignmentEditor({
  student,
  review,
  library,
  current,
  onSaved,
  onDone,
  onCancel,
  onReload,
}: Props) {
  const { t: label } = useTranslation('school-assignments')
  const stored = current?.plan
  const policy = stored?.policy
  const reduce = current?.status === 'published'
  const canSetTime = student.permissions.includes('manage_learning_time')
  const [selection, setSelection] = useState<Selection>({
    ...stored?.selection,
    whole: stored?.selection.whole ?? false,
    pages: [],
    ranges: [],
  })
  const [range, setRange] = useState(printSelection(stored?.selection))
  const [goals, setGoals] = useState<readonly Goal[]>(stored?.goals ?? [])
  const [target, setTarget] = useState<number | undefined>(stored?.target ?? 3)
  const [recall, setRecall] = useState<2 | 3>(stored?.recall_days ?? 2)
  const [english, setEnglish] = useState(library.english && (stored?.english ?? true))
  const [deadline, setDeadline] = useState(stored?.deadline ?? '')
  const [minutes, setMinutes] = useState(
    String(policy ? policy.allowance_seconds / 60 : (library.daily_minutes ?? ''))
  )
  const [mode, setMode] = useState<Policy['mode'] | ''>(policy?.mode ?? '')
  const [extra, setExtra] = useState(
    policy?.extension_seconds ? String(policy.extension_seconds / 60) : ''
  )
  const [busy, setBusy] = useState(false)
  const [submitted, setSubmitted] = useState(false)
  const [message, setMessage] = useState('')
  const [failure, setFailure] = useState('')
  const [draft, setDraft] = useState(current)
  const [preview, setPreview] = useState<Assignment>()
  const [issues, setIssues] = useState<Assignment['issues']>([])
  const requestId = useRef<string | null>(null)
  const form = useRef<HTMLDivElement>(null)
  const material = selectedMaterial(review, selection, range)
  const validGoals =
    goals.length > 0 && goals.every(goal => material.concepts.includes(goal.concept))
  const dateValid = /^\d{4}-\d{2}-\d{2}$/.test(deadline)
  const timeInvalid = canSetTime && (!!mode || submitted) && !minutesValid(minutes)
  const extraInvalid = mode === 'limited' && !minutesValid(extra)
  function fail(error: unknown) {
    setFailure(isApiError(error) && error.status === 409 ? 'conflict' : 'failed')
  }
  function focus(id: string) {
    const panel = form.current
    requestAnimationFrame(() => panel?.querySelector<HTMLElement>('#' + id)?.focus())
  }
  function choose(concept: Goal['concept'], value: string) {
    const other = goals.filter(goal => goal.concept !== concept)
    setGoals(value ? [...other, { concept, goal: value }] : other)
  }
  async function save(check: boolean) {
    if (busy) return
    setMessage('')
    setIssues([])
    setFailure('')
    setSubmitted(check || extraInvalid)
    if (
      material.issues.some(issue => issue.code === 'invalidRange') ||
      (check && material.issues.length)
    ) {
      focus('selection')
      return
    }
    if (!reduce) {
      if (check && !validGoals) {
        focus('goals')
        return
      }
      if (check && !target) {
        focus('target')
        return
      }
      if (check && !dateValid) {
        focus('deadline')
        return
      }
      if (check && !mode) {
        focus('policy')
        return
      }
      if (mode && !minutesValid(minutes)) {
        focus('minutes')
        return
      }
      if (extraInvalid) {
        focus('extra')
        return
      }
    }
    setBusy(true)
    try {
      let item = draft
      if (!reduce) {
        const plan: Plan = {
          selection: material.selection,
          goals,
          target: target ?? null,
          deadline: deadline || null,
          recall_days: recall,
          english,
          policy: mode
            ? {
                mode,
                allowance_seconds: Number(minutes) * 60,
                extension_seconds: mode === 'limited' ? Number(extra) * 60 : 0,
              }
            : null,
        }
        if (!item) {
          requestId.current ??= randomUuid()
          const body: New = { request_id: requestId.current, book_id: review.book.book_id, plan }
          item = await schoolSend<Assignment>(
            '/students/' + encodeURIComponent(student.student_id) + '/assignments',
            'POST',
            body
          )
        } else {
          const body: Edit = { version: item.version, plan }
          item = await schoolSend<Assignment>(
            '/assignments/' + encodeURIComponent(item.assignment_id),
            'PUT',
            body
          )
        }
        setDraft(item)
        onSaved(item)
        if (!check) {
          setMessage('saved')
          return
        }
      }
      if (!item) return
      const body: Review = {
        version: item.version,
        ...(reduce ? { selection: material.selection } : {}),
      }
      const candidate = await schoolSend<Assignment>(
        '/assignments/' + encodeURIComponent(item.assignment_id) + '/preview',
        'POST',
        body
      )
      if (!candidate.preview_id || candidate.issues.length) {
        setIssues(candidate.issues)
        focus('issues')
        return
      }
      setPreview(candidate)
      focus('preview')
    } catch (error) {
      fail(error)
    } finally {
      setBusy(false)
    }
  }
  async function confirm() {
    if (!preview?.preview_id || busy) return
    setBusy(true)
    setFailure('')
    try {
      const body: Confirm = { version: preview.version, preview_id: preview.preview_id }
      const result = await schoolSend<Assignment>(
        '/assignments/' +
          encodeURIComponent(preview.assignment_id) +
          (reduce ? '/narrow' : '/publish'),
        'POST',
        body
      )
      onDone(result)
    } catch (error) {
      fail(error)
    } finally {
      setBusy(false)
    }
  }
  const problem = failure && (
    <div role="alert" className="space-y-2">
      <p>{label(failure)}</p>
      {failure === 'conflict' && (
        <button type="button" className="school-action" onClick={onReload}>
          {label('reload')}
        </button>
      )}
    </div>
  )
  const cancel = (
    <button type="button" className="school-action" disabled={busy} onClick={onCancel}>
      {label('cancel')}
    </button>
  )
  if (preview && preview.plan.policy && preview.plan.deadline)
    return (
      <div ref={form} className="school-card">
        <h2 className="text-xl font-semibold" tabIndex={-1} id="preview">
          {label('preview')}
        </h2>
        <p className="break-all font-medium">
          {student.name} · {preview.book_title}
        </p>
        <PrintedReferences references={preview.references} />
        <div>
          {preview.plan.goals?.map(goal => (
            <p key={goal.concept} lang="fi">
              {goal.goal}
            </p>
          ))}
          <p>
            {label('target')} · {label('level' + preview.plan.target)}
          </p>
          <p>
            {label('recall')} · {label(preview.plan.recall_days === 2 ? 'two' : 'three')}
          </p>
        </div>
        <AssignmentFacts
          policy={preview.plan.policy}
          date={preview.plan.deadline}
          overdue={preview.overdue}
          english={preview.plan.english}
        />
        <p className="rounded-xl bg-muted p-3">{label('boundary')}</p>
        {problem}
        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            className="school-primary"
            disabled={busy || failure === 'conflict'}
            onClick={() => void confirm()}
          >
            {label(busy ? 'saving' : reduce ? 'confirmReduction' : 'confirm')}
          </button>
          <button
            type="button"
            className="school-action"
            disabled={busy}
            onClick={() => {
              setPreview(undefined)
              setFailure('')
              focus('selection')
            }}
          >
            {label(reduce ? 'remove' : 'revise')}
          </button>
          {cancel}
        </div>
      </div>
    )
  return (
    <div ref={form} className="space-y-4">
      <h2 className="text-xl font-semibold">{label(reduce ? 'remove' : 'draft')}</h2>
      <p className="text-muted-foreground">{label(reduce ? 'reduceHint' : 'draftNote')}</p>
      <fieldset className="min-w-0 space-y-4" disabled={busy}>
        <MaterialPicker
          review={review}
          selection={selection}
          setSelection={setSelection}
          range={range}
          setRange={setRange}
          preview={material}
          submitted={submitted}
        />
        {!reduce && (
          <>
            <section className="school-card" id="goals" tabIndex={-1}>
              <h3 className="text-xl font-semibold">{label('goals')}</h3>
              <p>{label('goalHint')}</p>
              {(['unit_comparison', 'equivalence'] as const).map(concept => {
                const value = goals.find(goal => goal.concept === concept)?.goal ?? ''
                if (!value && !material.concepts.includes(concept)) return null
                return (
                  <label className="block" key={concept}>
                    {label(concept)}
                    <select
                      className={field}
                      value={value}
                      onChange={event => choose(concept, event.target.value)}
                    >
                      <option value="">{label('skip')}</option>
                      {library.goals
                        .filter(goal => goal.concept === concept)
                        .map(goal => (
                          <option lang="fi" key={goal.goal} value={goal.goal}>
                            {goal.goal}
                          </option>
                        ))}
                    </select>
                    {value && (
                      <span lang="fi" className="mt-1 block text-sm">
                        {value}
                      </span>
                    )}
                  </label>
                )
              })}
              {!material.concepts.length && <p>{label('invalidSource')}</p>}
              {submitted && !validGoals && (
                <p role="alert">{label(goals.length ? 'not_covered' : 'required')}</p>
              )}
              <div className="grid gap-3 sm:grid-cols-2">
                <label>
                  {label('target')}
                  <select
                    id="target"
                    className={field}
                    value={target ?? ''}
                    onChange={event => setTarget(Number(event.target.value) || undefined)}
                  >
                    {[1, 2, 3, 4, 5].map(level => (
                      <option key={level} value={level}>
                        {label('level' + level)}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  {label('deadline')}
                  <input
                    id="deadline"
                    type="date"
                    className={field}
                    value={deadline}
                    aria-invalid={submitted && !dateValid}
                    onChange={event => setDeadline(event.target.value)}
                  />
                </label>
              </div>
              {submitted && !dateValid && <p role="alert">{label('deadlineError')}</p>}
              <p className="text-sm text-muted-foreground">
                {label('targetOnly')} · {label('outcome' + target)}
              </p>
              <div className="grid gap-3 sm:grid-cols-2">
                <label>
                  {label('recall')}
                  <select
                    className={field}
                    value={recall}
                    onChange={event => setRecall(event.target.value === '3' ? 3 : 2)}
                  >
                    <option value="2">{label('two')}</option>
                    <option value="3">{label('three')}</option>
                  </select>
                </label>
                <label className="school-option">
                  <input
                    type="checkbox"
                    checked={english}
                    disabled={!library.english}
                    onChange={event => setEnglish(event.target.checked)}
                  />
                  {label('english')}
                </label>
              </div>
            </section>
            <section className="school-card" id="policy" tabIndex={-1}>
              <h3 className="text-xl font-semibold">{label('policy')}</h3>
              {library.daily_minutes && <p>{label('inherited', { n: library.daily_minutes })}</p>}
              {!canSetTime && <p>{label('noTimePermission')}</p>}
              <fieldset className="min-w-0 space-y-3" disabled={!canSetTime}>
                <label className="block">
                  {label('allowance')}
                  <input
                    id="minutes"
                    type="number"
                    min={1}
                    max={240}
                    className={field}
                    value={minutes}
                    onChange={event => setMinutes(event.target.value)}
                    aria-invalid={timeInvalid}
                  />
                </label>
                {timeInvalid && <p role="alert">{label('timeError')}</p>}
                {(['strict', 'flexible', 'limited'] as const).map(choice => (
                  <div key={choice}>
                    <label className="school-option font-medium">
                      <input
                        type="radio"
                        name="mode"
                        checked={mode === choice}
                        onChange={() => setMode(choice)}
                        aria-describedby={choice + '-info'}
                      />
                      {label(choice)}
                    </label>
                    <p id={choice + '-info'} className="text-sm text-muted-foreground">
                      {label(choice + 'Hint')}
                    </p>
                  </div>
                ))}
                {submitted && !mode && <p role="alert">{label('chooseMode')}</p>}
                {mode === 'limited' && (
                  <label className="block">
                    {label('extra')}
                    <input
                      id="extra"
                      type="number"
                      min={1}
                      max={240}
                      className={field}
                      value={extra}
                      onChange={event => setExtra(event.target.value)}
                      aria-invalid={submitted && extraInvalid}
                    />
                  </label>
                )}
                {submitted && extraInvalid && <p role="alert">{label('timeError')}</p>}
              </fieldset>
            </section>
          </>
        )}
      </fieldset>
      {!!issues.length && (
        <div role="alert" id="issues" tabIndex={-1}>
          {issues.map((issue, index) => (
            <p key={index}>
              {label(issue.field)} · {label(issue.code)} {issue.printed}
            </p>
          ))}
        </div>
      )}
      {problem}
      {message && <p role="status">{label(message)}</p>}
      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          className="school-primary"
          disabled={busy}
          onClick={() => void save(true)}
        >
          {label(busy ? 'saving' : reduce ? 'reviewReduction' : 'check')}
        </button>
        {!reduce && (
          <button
            type="button"
            className="school-action"
            disabled={busy}
            onClick={() => void save(false)}
          >
            {label('save')}
          </button>
        )}
        {cancel}
      </div>
    </div>
  )
}
