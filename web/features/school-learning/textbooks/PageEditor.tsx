'use client'

import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import Image from 'next/image'
import { AlertCircle, Camera, Check, ChevronLeft } from 'lucide-react'
import type {
  SchemaSchoolPage as Page,
  SchemaSchoolPageContent as Content,
  SchemaSchoolRegion as Region,
} from '@/contracts/generated/api'
import { ConfirmDialog } from '@/components/ui/ConfirmDialog'
import { apiUrl, requestVoid } from '@/shared/api/client'
import { isApiError } from '@/shared/api/errors'
import { schoolSend, schoolGet, schoolHeaders } from '../api'
import { field } from './NewBook'

type Props = { page: Page; onDone: () => void; onClose: () => void; onReplace: () => void }

export function previewUrl(page: Page, thumbnail = false) {
  return apiUrl(
    '/api/school/pages/' +
      encodeURIComponent(page.page_id) +
      '/source?revision=' +
      page.revision +
      (thumbnail ? '&thumbnail=true' : '')
  )
}

function Area({
  box,
  index,
  issue = false,
}: {
  box: Region['box']
  index: number
  issue?: boolean
}) {
  const [x, y, right, bottom] = box
  return (
    <div
      aria-hidden
      className={
        'pointer-events-none absolute border-2 ' +
        (issue ? 'border-amber-600 bg-amber-200/20' : 'border-blue-700')
      }
      style={{
        left: x / 10 + '%',
        top: y / 10 + '%',
        width: (right - x) / 10 + '%',
        height: (bottom - y) / 10 + '%',
      }}
    >
      {!issue && <span className="bg-blue-800 px-2 py-1 text-sm text-white">{index + 1}</span>}
    </div>
  )
}

function EditRegion({
  region,
  index,
  onChange,
  onRemove,
}: {
  region: Region
  index: number
  onChange: (r: Region) => void
  onRemove?: () => void
}) {
  const { t: label } = useTranslation('school-textbooks')
  return (
    <fieldset className="min-w-0 space-y-3 rounded-xl border border-border p-3">
      <legend className="px-2 font-semibold">{label('region', { n: index + 1 })}</legend>
      <label className="block">
        {label('section')}
        <input
          className={field}
          maxLength={120}
          value={region.section}
          onChange={event => onChange({ ...region, section: event.target.value })}
        />
      </label>
      <label className="block">
        {label('text')}
        <textarea
          className={field}
          rows={5}
          lang="fi"
          maxLength={12000}
          value={region.text}
          onChange={event => onChange({ ...region, text: event.target.value })}
        />
      </label>
      <fieldset>
        <legend>{label('concepts')}</legend>
        {(['unit_comparison', 'equivalence'] as const).map(concept => (
          <label key={concept} className="flex min-h-11 items-center gap-2">
            <input
              type="checkbox"
              checked={region.concepts.includes(concept)}
              onChange={event =>
                onChange({
                  ...region,
                  concepts: event.target.checked
                    ? [...region.concepts, concept]
                    : region.concepts.filter(c => c !== concept),
                })
              }
            />
            {label(concept)}
          </label>
        ))}
        <p className="text-sm text-muted-foreground">{label('variants')}</p>
      </fieldset>
      <details open={!!onRemove}>
        <summary className="min-h-11 cursor-pointer py-2">{label('bounds')}</summary>
        <p className="text-sm text-muted-foreground">{label('boundsHelp')}</p>
        <div className="grid grid-cols-2 gap-2">
          {['left', 'top', 'right', 'bottom'].map((side, i) => (
            <label key={side}>
              {label(side)}
              <input
                className={field}
                type="number"
                min={0}
                max={1000}
                value={region.box[i]}
                onChange={event => {
                  const box: [number, number, number, number] = [...region.box]
                  box[i] = Number(event.target.value)
                  onChange({ ...region, box })
                }}
              />
            </label>
          ))}
        </div>
      </details>
      {onRemove && (
        <button type="button" className="school-action" onClick={onRemove}>
          {label('removeRegion')}
        </button>
      )}
    </fieldset>
  )
}

export function PageEditor({ page, onDone, onClose, onReplace }: Props) {
  const { t: label } = useTranslation('school-textbooks')
  const [initial] = useState(page.content)
  const [form, setForm] = useState<Content>(initial)
  const [resolved, setResolved] = useState(false)
  const [confirmed, setConfirmed] = useState(false)
  const [discard, setDiscard] = useState(false)
  const [first, setFirst] = useState<Content>()
  const [missing, setMissing] = useState(false)
  const [loaded, setLoaded] = useState(false)
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState<string>()
  const path = '/pages/' + encodeURIComponent(page.page_id)
  const issues = [...form.issues, ...page.conflicts]
  const dirty = form !== initial || resolved
  function split() {
    const last = form.regions[form.regions.length - 1]
    const [x, y, right, bottom] = last.box
    const middle = Math.floor((bottom + y) / 2)
    if (middle <= y) return
    setForm({
      ...form,
      regions: [
        ...form.regions.slice(0, -1),
        { ...last, box: [x, y, right, middle], concepts: [], text: '' },
        { section: '', text: '', concepts: [], box: [x, middle, right, bottom] },
      ],
    })
  }
  async function send(action: 'save' | 'verify' | 'discard' | 'first') {
    if (busy) return
    setBusy(true)
    setFailure(undefined)
    try {
      const revision = page.revision
      if (action === 'first') {
        setFirst(await schoolGet<Content>(path + '/first-pass'))
        return
      }
      if (action === 'discard') {
        await requestVoid('/api/school' + path + '/discard', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', ...schoolHeaders() },
          body: JSON.stringify({ revision }),
        })
        onClose()
      } else if (action === 'save') {
        await schoolSend(path, 'PATCH', {
          revision,
          content: { ...form, issues: resolved ? [] : form.issues },
        })
      } else {
        await schoolSend(path + '/verify', 'POST', { revision })
      }
      onDone()
    } catch (error) {
      setFailure(
        isApiError(error) && error.status === 409
          ? 'conflict'
          : isApiError(error) && error.status === 422
            ? 'validation'
            : 'failed'
      )
    } finally {
      setBusy(false)
      setDiscard(false)
    }
  }
  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button type="button" className="school-action" onClick={onClose}>
          <ChevronLeft size={18} aria-hidden />
          {label('close')}
        </button>
        <button type="button" className="school-action" disabled={busy} onClick={onReplace}>
          <Camera size={18} aria-hidden />
          {label('replaceSource')}
        </button>
      </div>
      <h2 className="text-xl font-semibold">{label('compare')}</h2>
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="min-w-0 space-y-3 self-start lg:sticky lg:top-4">
          <p>
            {label(page.file_type === 'pdf' ? 'pdfPosition' : 'photograph', { n: page.locator })}
          </p>
          <div className="max-h-[70dvh] overflow-auto rounded-xl border border-border bg-muted">
            {missing ? (
              <p className="p-4" role="alert">
                {label('unavailable')}
              </p>
            ) : (
              <div className="relative">
                <Image
                  className="h-auto w-full"
                  src={previewUrl(page)}
                  alt={label('original')}
                  width={1200}
                  height={1800}
                  unoptimized
                  onError={() => setMissing(true)}
                  onLoad={() => setLoaded(true)}
                />
                {form.regions.map(({ box }, index) =>
                  form.regions.length > 1 || box.join(',') !== '0,0,1000,1000' ? (
                    <Area key={index} index={index} box={box} />
                  ) : null
                )}
                {issues.map(({ box }, index) => (
                  <Area issue key={index} index={index} box={box} />
                ))}
              </div>
            )}
          </div>
          {issues.length > 0 && (
            <div className="space-y-2 rounded-xl border border-border bg-card p-3">
              <h3 className="flex items-center gap-2 font-semibold">
                <AlertCircle size={18} aria-hidden />
                {label('concern')}
              </h3>
              <ul className="list-disc space-y-1 pl-5">
                {issues.map((issue, index) => (
                  <li key={index}>
                    {label(issue.code === 'printed' ? 'missingNumber' : issue.code)}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
        <div className="min-w-0 space-y-4 rounded-2xl border border-border bg-card p-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <label>
              {label('printed')}
              <input
                type="number"
                min={1}
                max={9999}
                className={field}
                value={form.printed ?? ''}
                onChange={event =>
                  setForm({ ...form, printed: Number(event.target.value) || null })
                }
              />
            </label>
            <label>
              {label('chapter')}
              <input
                maxLength={120}
                className={field}
                value={form.chapter}
                onChange={event => setForm({ ...form, chapter: event.target.value })}
              />
            </label>
            <label>
              {label('exercises')}
              <textarea
                className={field}
                maxLength={2000}
                value={form.exercises}
                onChange={event => setForm({ ...form, exercises: event.target.value })}
              />
            </label>
            <label>
              {label('visuals')}
              <textarea
                className={field}
                maxLength={2000}
                value={form.visuals}
                onChange={event => setForm({ ...form, visuals: event.target.value })}
              />
            </label>
          </div>
          {form.regions.map((region, index) => (
            <EditRegion
              key={index}
              region={region}
              index={index}
              onChange={updated =>
                setForm({
                  ...form,
                  regions: form.regions.map((r, i) => (i === index ? updated : r)),
                })
              }
              onRemove={
                form.regions.length === 1
                  ? undefined
                  : () => setForm({ ...form, regions: form.regions.filter((_, i) => i !== index) })
              }
            />
          ))}
          {form.regions.length < 12 && (
            <button type="button" className="school-action" onClick={split}>
              {label('addRegion')}
            </button>
          )}
          <p className="text-sm text-muted-foreground">
            {label(page.verified ? 'correctionHint' : 'reviewHint')}
          </p>
          {form.issues.length > 0 && (
            <label className="flex min-h-11 items-center gap-2">
              <input
                type="checkbox"
                checked={resolved}
                onChange={event => setResolved(event.target.checked)}
              />
              {label('resolved')}
            </label>
          )}
          {!page.verified && (
            <label className="flex min-h-11 items-center gap-2">
              <input
                type="checkbox"
                disabled={dirty || !!issues.length || missing || !loaded}
                checked={confirmed}
                onChange={event => setConfirmed(event.target.checked)}
              />
              {label('verifiedSkill')}
            </label>
          )}
          {failure && (
            <p role="alert">
              {label(failure)}{' '}
              {failure === 'conflict' && (
                <button className="school-action" type="button" onClick={onDone}>
                  {label('retry')}
                </button>
              )}
            </p>
          )}
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className={dirty ? 'school-primary' : 'school-action'}
              disabled={busy || !dirty}
              onClick={() => void send('save')}
            >
              {label('save')}
            </button>
            {!page.verified && (
              <>
                <button
                  type="button"
                  disabled={busy || dirty || !confirmed || !!issues.length || missing || !loaded}
                  className="school-primary"
                  onClick={() => void send('verify')}
                >
                  <Check size={18} aria-hidden />
                  {label('confirm')}
                </button>
                <button
                  type="button"
                  className="school-action"
                  disabled={busy}
                  onClick={() => setDiscard(true)}
                >
                  {label('discard')}
                </button>
              </>
            )}
          </div>
          <button
            type="button"
            className="school-action"
            disabled={busy}
            onClick={() => void send('first')}
          >
            {label('firstPass')}
          </button>
          {first && (
            <div className="whitespace-pre-wrap break-words rounded-xl bg-muted p-3 text-sm">
              {[
                first.chapter,
                first.printed,
                ...first.regions.flatMap(region => [region.section, region.text]),
                first.exercises,
                first.visuals,
                ...first.issues.map(issue =>
                  label(issue.code === 'printed' ? 'missingNumber' : issue.code)
                ),
              ]
                .filter(Boolean)
                .join('\n')}
            </div>
          )}
        </div>
      </div>
      <ConfirmDialog
        open={discard}
        title={label('discardPrompt')}
        confirmLabel={label('discard')}
        cancelLabel={label('cancel')}
        tone="danger"
        busy={busy}
        onCancel={() => setDiscard(false)}
        onConfirm={() => void send('discard')}
      />
    </section>
  )
}
