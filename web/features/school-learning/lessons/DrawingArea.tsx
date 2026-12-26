'use client'

import { useRef, useState, type PointerEvent } from 'react'
import { Redo2, Undo2 } from 'lucide-react'
import { field, secondary, useWords, type Answer, type Model } from './common'

type Stroke = NonNullable<Answer['strokes']>[number]
type Point = Stroke[number]
type Ink = Pick<Answer, 'model' | 'strokes'>
const start: Model = {
  left_parts: 2,
  left_shaded: 0,
  right_parts: 2,
  right_shaded: 0,
  wholes: 'equal',
}
const canvas =
  'block aspect-[5/2] w-full rounded-xl border border-input bg-background text-foreground'
const limit = 8192

function line(points: Stroke) {
  return points.map(([x, y]) => x * 640 + ',' + y * 256).join(' ')
}

function Lines({ strokes }: { strokes: readonly Stroke[] }) {
  return (
    <g
      fill="none"
      stroke="currentColor"
      strokeWidth="3"
      strokeLinejoin="round"
      strokeLinecap="round"
    >
      {strokes.map((path, i) =>
        path.length === 1 ? (
          <circle key={i} cx={path[0][0] * 640} cy={path[0][1] * 256} r="1.5" fill="currentColor" />
        ) : (
          <polyline key={i} points={line(path)} />
        )
      )}
    </g>
  )
}

export function Strip({ title, parts, shaded }: { title: string; parts: number; shaded: number }) {
  const lessonText = useWords()
  return (
    <div
      role="img"
      aria-label={lessonText('modelLabel', { side: title, parts, shaded })}
      className="flex h-11 overflow-hidden rounded-lg border-2 border-current"
    >
      {Array.from({ length: parts }, (_, i) => (
        <span
          key={i}
          aria-hidden
          className={
            'flex-1 border-current ' +
            (i ? 'border-l ' : '') +
            (i < shaded ? 'bg-primary' : 'bg-background')
          }
        />
      ))}
    </div>
  )
}

function ModelEditor({ value, onChange }: { value: Model; onChange?: (model: Model) => void }) {
  const lessonText = useWords()
  return (
    <div className="space-y-4">
      <label className="flex flex-wrap items-center gap-2">
        {lessonText('wholes')}
        <select
          disabled={!onChange}
          className={field}
          value={value.wholes}
          onChange={event =>
            onChange?.({ ...value, wholes: event.target.value === 'equal' ? 'equal' : 'unknown' })
          }
        >
          <option value="equal">{lessonText('equal')}</option>
          <option value="unknown">{lessonText('unknown')}</option>
        </select>
      </label>
      {(['left', 'right'] as const).map(side => {
        const title = lessonText(side === 'left' ? 'top' : 'bottom')
        const places = (side + '_parts') as 'left_parts' | 'right_parts'
        const shaded = (side + '_shaded') as 'left_shaded' | 'right_shaded'
        return (
          <div key={side} className="space-y-2">
            <p className="font-medium">{title}</p>
            <Strip title={title} parts={value[places]} shaded={value[shaded]} />
            {onChange && (
              <div className="flex flex-wrap gap-3">
                <label className="flex flex-wrap items-center gap-2">
                  {lessonText('parts')}
                  <select
                    className={field}
                    aria-label={title + ' ' + lessonText('parts')}
                    value={value[places]}
                    onChange={e => {
                      const count = Number(e.target.value)
                      onChange({
                        ...value,
                        [places]: count,
                        [shaded]: Math.min(count, value[shaded]),
                      })
                    }}
                  >
                    {Array.from({ length: 11 }, (_, i) => (
                      <option key={i}>{i + 2}</option>
                    ))}
                  </select>
                </label>
                <label className="flex flex-wrap items-center gap-2">
                  {lessonText('shaded')}
                  <select
                    className={field}
                    aria-label={title + ' ' + lessonText('shaded')}
                    value={value[shaded]}
                    onChange={e => onChange({ ...value, [shaded]: Number(e.target.value) })}
                  >
                    {Array.from({ length: value[places] + 1 }, (_, i) => (
                      <option key={i}>{i}</option>
                    ))}
                  </select>
                </label>
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}

export function SubmittedDrawing({ value }: { value: Ink }) {
  const lessonText = useWords()
  return (
    <div className="space-y-3">
      {!!value.strokes?.length && (
        <svg viewBox="0 0 640 256" className={canvas} role="img" aria-label={lessonText('scratch')}>
          <Lines strokes={value.strokes} />
        </svg>
      )}
      {value.model && <ModelEditor value={value.model} />}
    </div>
  )
}

function point(event: PointerEvent<SVGSVGElement>): Point {
  const area = event.currentTarget.getBoundingClientRect()
  const clamp = (n: number) => Math.round(Math.max(0, Math.min(1, n)) * 10000) / 10000
  return [
    clamp((event.clientX - area.left) / (area.width || 1)),
    clamp((event.clientY - area.top) / (area.height || 1)),
  ]
}

export function DrawingArea({
  answer,
  onChange,
}: {
  answer: Answer
  onChange: (value: Answer) => void
}) {
  const lessonText = useWords()
  const [undo, setUndo] = useState<Ink[]>([])
  const [redo, setRedo] = useState<Ink[]>([])
  const [active, setActive] = useState<Stroke>([])
  const pointer = useRef<number | null>(null)
  const strokes = answer.strokes ?? []
  const ink = { strokes, model: answer.model }
  const capacity = Math.min(1024, limit - strokes.reduce((n, list) => n + list.length, 0))
  const full = strokes.length >= 128 || capacity <= 0
  function update(next: Ink) {
    setUndo(history => [...history.slice(-39), ink])
    setRedo([])
    onChange({ ...answer, ...next })
  }
  function finish(event: PointerEvent<SVGSVGElement>) {
    if (event.pointerId !== pointer.current) return
    pointer.current = null
    if (active.length) update({ ...ink, strokes: [...strokes, active] })
    setActive([])
  }
  return (
    <div className="space-y-3 rounded-xl bg-muted/50 p-3">
      <p>{lessonText('scratchNote')}</p>
      <svg
        viewBox="0 0 640 256"
        className={canvas + ' touch-none select-none'}
        role="img"
        aria-label={lessonText('scratch')}
        onPointerDown={event => {
          if (full || pointer.current !== null || event.button !== 0) return
          pointer.current = event.pointerId
          event.currentTarget.setPointerCapture?.(event.pointerId)
          setActive([point(event)])
        }}
        onPointerMove={event => {
          if (event.pointerId !== pointer.current) return
          const next = point(event)
          setActive(current => (current.length < capacity ? [...current, next] : current))
        }}
        onPointerUp={finish}
        onPointerCancel={finish}
        onLostPointerCapture={finish}
      >
        <Lines strokes={active.length ? [...strokes, active] : strokes} />
      </svg>
      {full && <p role="status">{lessonText('limitDrawing')}</p>}
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className={secondary}
          disabled={!undo.length}
          onClick={() => {
            setRedo([...redo, ink])
            setUndo(undo.slice(0, -1))
            onChange({ ...answer, ...undo[undo.length - 1] })
          }}
        >
          <Undo2 size={18} aria-hidden />
          {lessonText('undo')}
        </button>
        <button
          type="button"
          className={secondary}
          disabled={!redo.length}
          onClick={() => {
            setUndo([...undo, ink])
            setRedo(redo.slice(0, -1))
            onChange({ ...answer, ...redo[redo.length - 1] })
          }}
        >
          <Redo2 size={18} aria-hidden />
          {lessonText('redo')}
        </button>
        <button
          type="button"
          className={secondary}
          disabled={!strokes.length}
          onClick={() => update({ ...ink, strokes: [] })}
        >
          {lessonText('clear')}
        </button>
        <button
          type="button"
          className={secondary}
          onClick={() => update({ ...ink, model: answer.model ? null : start })}
        >
          {lessonText(answer.model ? 'removeStrips' : 'addStrips')}
        </button>
      </div>
      {answer.model && (
        <ModelEditor value={answer.model} onChange={model => update({ ...ink, model })} />
      )}
    </div>
  )
}
