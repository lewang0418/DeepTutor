'use client'

import { useEffect, useRef, useState, type ChangeEvent } from 'react'
import { ArrowDown, ArrowUp, Camera, Files, FileText, X } from 'lucide-react'
import Image from 'next/image'
import { useTranslation } from 'react-i18next'
import type { SchemaSchoolPage, SchemaSchoolImport } from '@/contracts/generated/api'
import { requestJson } from '@/shared/api/client'
import { schoolHeaders } from '../api'
import { isApiError } from '@/shared/api/errors'

type Pending = {
  id: string
  file: File
  url: string
  accepted: boolean
  failed: boolean
  ready: boolean
}
type Props = {
  bookId: string
  replace?: SchemaSchoolPage
  onDone: () => void
  onCancel: () => void
}
const formats = ['image/jpeg', 'image/webp', 'image/png']
const limit = 200 * 1024 * 1024

function FileChoice({
  title,
  onChoose,
  camera = false,
  multiple = false,
  allowPdf = false,
  disabled = false,
}: {
  title: string
  onChoose: (files: File[]) => void
  camera?: boolean
  multiple?: boolean
  allowPdf?: boolean
  disabled?: boolean
}) {
  function input(event: ChangeEvent<HTMLInputElement>) {
    const files = Array.from(event.currentTarget.files ?? [])
    event.currentTarget.value = ''
    if (files.length) onChoose(files)
  }
  return (
    <label className="school-action cursor-pointer focus-within:ring-2 focus-within:ring-ring">
      {camera ? <Camera size={18} aria-hidden /> : <Files size={18} aria-hidden />}
      {title}
      <input
        className="sr-only"
        type="file"
        accept={
          camera ? 'image/*' : [...formats, ...(allowPdf ? ['application/pdf'] : [])].join(',')
        }
        capture={camera ? 'environment' : undefined}
        multiple={multiple}
        onChange={input}
        disabled={disabled}
      />
    </label>
  )
}

function Preview({
  item,
  position,
  onReady,
  onError,
}: {
  item: Pending
  position: number
  onReady: () => void
  onError: () => void
}) {
  const { t: label } = useTranslation('school-textbooks')
  const { failed, file, url } = item
  if (file.type === 'application/pdf')
    return (
      <div className="flex items-center gap-3 p-3 text-sm">
        <FileText aria-hidden />
        {label('pdfHint')}
      </div>
    )
  if (failed) return <p role="alert">{label('invalidPreview')}</p>
  return url ? (
    <Image
      className="h-auto max-h-96 w-full object-contain"
      src={url}
      alt={label('preview', { n: position + 1 })}
      width={480}
      height={680}
      unoptimized
      onError={onError}
      onLoad={onReady}
    />
  ) : null
}

export function TextbookImporter({ bookId, replace, onDone, onCancel }: Props) {
  const { t: label } = useTranslation('school-textbooks')
  const [items, setItems] = useState<Pending[]>([])
  const [batch, setBatch] = useState<string>()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string>()
  const active = useRef<AbortController | null>(null)
  const previews = useRef(new Set<string>())
  const [invalid, setInvalid] = useState<number>()
  useEffect(() => {
    const urls = previews.current
    return () => {
      active.current?.abort()
      urls.forEach(url => URL.revokeObjectURL(url))
    }
  }, [])
  function release(item: Pending) {
    URL.revokeObjectURL(item.url)
    previews.current.delete(item.url)
  }
  const sent = items.filter(item => item.accepted).length
  function select(files: File[], index?: number) {
    if ((batch && index !== invalid) || busy) return
    if (
      files.some(
        file =>
          !file.size ||
          file.size > limit ||
          !(formats.includes(file.type) || (!replace && file.type === 'application/pdf'))
      ) ||
      (index === undefined && files.length + items.length > 400)
    ) {
      setError('invalidFile')
      return
    }
    const added = files.map(file => {
      const url = URL.createObjectURL(file)
      previews.current.add(url)
      return {
        id: crypto.randomUUID(),
        file,
        url,
        accepted: false,
        failed: false,
        ready: file.type === 'application/pdf',
      }
    })
    if (index !== undefined) release(items[index])
    setInvalid(undefined)
    setError(undefined)
    // A preview can finish decoding in the same frame as a user edit.
    setItems(current =>
      index === undefined
        ? [...current, ...added]
        : current.map(entry => (entry.id === items[index].id ? added[0] : entry))
    )
  }
  function move(index: number, to: number) {
    setItems(current => {
      const next = [...current]
      next.splice(to, 0, ...next.splice(index, 1))
      return next
    })
  }
  async function submit() {
    if (active.current || !items.length) return
    const id = batch ?? crypto.randomUUID()
    const controller = new AbortController()
    active.current = controller
    setBatch(id)
    setBusy(true)
    setError(undefined)
    let position = 0
    try {
      for (const [index, item] of items.entries()) {
        if (item.accepted) continue
        position = index
        const data = new FormData()
        data.set('batch_id', id)
        data.set('item_id', item.id)
        data.set('position', String(index))
        if (replace) {
          data.set('replace_id', replace.page_id)
          data.set('replace_revision', String(replace.revision))
        }
        data.set('file', item.file)
        await requestJson<SchemaSchoolImport>(
          '/api/school/textbooks/' + encodeURIComponent(bookId) + '/imports',
          {
            method: 'POST',
            headers: schoolHeaders(),
            cache: 'no-store',
            body: data,
            signal: controller.signal,
          }
        )
        if (controller.signal.aborted) return
        setItems(current =>
          current.map(entry => (entry.id === item.id ? { ...entry, accepted: true } : entry))
        )
      }
      onDone()
    } catch (cause) {
      if (controller.signal.aborted) return
      if (isApiError(cause) && cause.status === 409) setError('conflict')
      else if (isApiError(cause) && (cause.status === 413 || cause.status === 422)) {
        // Validation happened before acceptance. Keep the batch ID and all confirmed items.
        setInvalid(position)
        setError('invalidFile')
      } else setError('partial')
    } finally {
      active.current = null
      setBusy(false)
    }
  }
  return (
    <section className="space-y-4 rounded-2xl border border-border bg-card p-4 md:p-6">
      <h2 className="text-xl font-semibold">{label(replace ? 'replaceSource' : 'add')}</h2>
      <p>{label('photoGuide')}</p>
      {!batch && (!replace || !items.length) && (
        <div className="flex flex-wrap gap-2">
          <FileChoice title={label('capture')} onChoose={files => select(files)} camera />
          <FileChoice
            title={label(replace ? 'chooseOne' : 'chooseFiles')}
            onChoose={files => select(files)}
            multiple={!replace}
            allowPdf={!replace}
          />
        </div>
      )}
      <p className="text-sm text-muted-foreground">{label('formats')}</p>
      <ol className="space-y-3">
        {items.map((item, index) => {
          const n = index + 1
          return (
            <li key={item.id} className="rounded-xl border border-border bg-background p-3">
              <p className="mb-2 break-all text-sm font-medium">
                {n}. {item.file.name}
              </p>
              <Preview
                item={item}
                position={index}
                onReady={() =>
                  setItems(current =>
                    current.map(entry => (entry.id === item.id ? { ...entry, ready: true } : entry))
                  )
                }
                onError={() =>
                  setItems(current =>
                    current.map(entry =>
                      entry.id === item.id ? { ...entry, failed: true } : entry
                    )
                  )
                }
              />
              {item.accepted ? (
                <p>{label('uploaded')}</p>
              ) : (
                (!batch || invalid === index) && (
                  <div className="mt-3 flex flex-wrap gap-2">
                    {!batch && items.length > 1 && (
                      <>
                        <button
                          type="button"
                          className="school-action"
                          disabled={!index}
                          aria-label={label('earlier', { n })}
                          onClick={() => move(index, index - 1)}
                        >
                          <ArrowUp aria-hidden size={18} />
                        </button>
                        <button
                          type="button"
                          className="school-action"
                          disabled={index === items.length - 1}
                          aria-label={label('later', { n })}
                          onClick={() => move(index, index + 1)}
                        >
                          <ArrowDown aria-hidden size={18} />
                        </button>
                      </>
                    )}
                    <FileChoice
                      title={label('retake', { n })}
                      camera
                      onChoose={files => select(files, index)}
                    />
                    <FileChoice
                      title={label('replace', { n })}
                      allowPdf={!replace}
                      onChoose={files => select(files, index)}
                    />
                    {!batch && (
                      <button
                        type="button"
                        className="school-action"
                        aria-label={label('remove', { n })}
                        onClick={() => {
                          release(item)
                          setItems(current => current.filter(other => other.id !== item.id))
                        }}
                      >
                        <X aria-hidden size={18} />
                      </button>
                    )}
                  </div>
                )
              )}
            </li>
          )
        })}
      </ol>
      {busy && <p role="status">{label('sending', { done: sent, total: items.length })}</p>}
      {items.some(item => !item.ready && !item.failed) && (
        <p role="status">{label('awaitPreview')}</p>
      )}
      {error && <p role="alert">{label(error)}</p>}
      <div className="flex flex-wrap gap-2">
        {items.length > 0 && (
          <button
            type="button"
            disabled={
              busy ||
              error === 'conflict' ||
              invalid !== undefined ||
              items.some(item => item.failed || !item.ready)
            }
            className="school-primary"
            onClick={() => void submit()}
          >
            {label(batch ? 'retryUpload' : 'send')}
          </button>
        )}
        <button
          type="button"
          disabled={busy}
          className="school-action"
          onClick={batch ? onDone : onCancel}
        >
          {label(batch ? 'close' : 'cancel')}
        </button>
      </div>
    </section>
  )
}
