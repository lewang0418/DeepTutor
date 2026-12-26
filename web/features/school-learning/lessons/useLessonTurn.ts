import { useEffect, useState } from 'react'
import { buildStartTurn } from '@/contracts/parse/turn-command'
import { TurnRuntimeClient } from '@/features/chat/transport/TurnRuntimeClient'
import { randomUuid } from '@/lib/random-uuid'

type Action = 'hint' | 'explain' | 'generate'
type Command = { action: Action; submission: string } | { turnId: string }

export function useLessonTurn(
  sessionId: string,
  exerciseId: string,
  turnId: string | null,
  refresh: () => void
) {
  const [request, setRequest] = useState<Command | null>(() => (turnId ? { turnId } : null))
  const [parts, setParts] = useState<string[]>([])
  const [error, setError] = useState<Action | null>(null)
  const [recovering, setRecovering] = useState(false)
  const [open, setOpen] = useState(Boolean(turnId))

  useEffect(() => {
    if (!request) return
    let action: Action = 'action' in request ? request.action : 'hint'
    let disposed = false
    const client = new TurnRuntimeClient({
      onStateChange(state) {
        if (!disposed) setRecovering(state === 'recovering')
      },
      onEvent(event) {
        if (disposed) return
        if (event.type === 'protocol_error') {
          setParts([])
          close(true)
          refresh()
          return
        }
        if (
          !('source' in event) ||
          event.session_id !== sessionId ||
          event.source !== 'deep_question'
        )
          return
        if (event.type === 'content' && event.content) {
          const text = event.content
          setParts(current => (current.includes(text) ? current : [...current, text]))
        }
        if (event.type === 'result' && event.metadata?.action === 'generate') action = 'generate'
        if (event.type === 'done') close(event.metadata?.status !== 'completed')
      },
    })
    function close(failed: boolean) {
      if (disposed) return
      disposed = true
      client.stop()
      setRequest(null)
      setRecovering(false)
      if (failed) setError(action)
      if (action === 'generate' || action === 'explain') refresh()
    }
    const timer = setTimeout(() => close(true), 35000)
    if ('turnId' in request) client.setResumeCursor(request.turnId, 0)
    client.connect()
    if ('action' in request) {
      client.send(
        buildStartTurn({
          content: '',
          session_id: sessionId,
          client_submission_id: request.submission,
          capability: 'deep_question',
          config: { school_exercise: exerciseId, action: request.action },
        })
      )
    }
    return () => {
      disposed = true
      clearTimeout(timer)
      client.stop()
    }
  }, [request, sessionId, exerciseId, refresh])

  function run(action: Action) {
    if (request) return
    setOpen(true)
    setError(null)
    setRequest({ action, submission: randomUuid() })
  }
  return {
    run,
    busy: Boolean(request),
    error,
    parts,
    recovering,
    open,
    setOpen,
    generating: request && 'action' in request && request.action === 'generate',
  }
}
