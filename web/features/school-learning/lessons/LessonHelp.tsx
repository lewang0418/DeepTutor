'use client'

import dynamic from 'next/dynamic'
import type { Ref } from 'react'
import { secondary, useWords } from './common'
import type { useLessonTurn } from './useLessonTurn'

const Strip = dynamic(() => import('./DrawingArea').then(mod => mod.Strip))

type Props = {
  turn: ReturnType<typeof useLessonTurn>
  english: boolean
  busy: boolean
  explain: boolean
  passage: Ref<HTMLButtonElement>
  openPassage: () => void
}

export function LessonHelp({ turn, english, busy, explain, passage, openPassage }: Props) {
  const lessonText = useWords()
  return (
    <aside aria-label={lessonText('hint')} className="space-y-3 rounded-xl bg-muted p-4">
      <div className="space-y-2" aria-live="polite">
        {turn.parts.map(({ text, english: translation, diagram }) => (
          <div className="space-y-2" key={text}>
            <p>{text}</p>
            {english && translation && <p lang="en">{translation}</p>}
            {diagram && (
              <figure className="space-y-2">
                <figcaption className="text-sm font-medium">
                  {lessonText('diagramLabel')}
                </figcaption>
                <Strip title={lessonText('top')} parts={diagram[0]} shaded={0} />
                <Strip title={lessonText('bottom')} parts={diagram[1]} shaded={0} />
              </figure>
            )}
          </div>
        ))}
        {turn.busy && <p>{lessonText(turn.recovering ? 'resumeNetwork' : 'helpLoading')}</p>}
        {turn.error && <p role="alert">{lessonText('helpFail')}</p>}
      </div>
      {(turn.helped || turn.error) && (
        <div className="flex flex-wrap gap-2">
          {turn.helped &&
            (['diagram', 'steps', 'example'] as const).map(method => (
              <button
                type="button"
                className={secondary}
                key={method}
                disabled={busy}
                onClick={() => turn.run(method)}
              >
                {lessonText(method)}
              </button>
            ))}
          <button type="button" ref={passage} className={secondary} onClick={openPassage}>
            {lessonText('passage')}
          </button>
          {explain && turn.helped && (
            <button
              className={secondary}
              type="button"
              disabled={busy}
              onClick={() => turn.run('explain')}
            >
              {lessonText('explainMore')}
            </button>
          )}
        </div>
      )}
    </aside>
  )
}
