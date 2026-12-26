import { useTranslation } from 'react-i18next'
import { isApiError } from '@/shared/api/errors'
import type { components } from '@/contracts/generated/api'

type Schema = components['schemas']
export type View = Schema['LessonView']
export type Task = Schema['LessonTask']
export type Draft = Schema['LessonDraft']
export type Answer = Schema['LessonAnswer']
export type Submission = Schema['LessonSubmission']
export type Outcome = Schema['LessonOutcome']
export type Model = Schema['StripModel']
export type Work = Schema['AttemptWork']
export type ObjectiveStatus = Schema['LessonStatus']
export type Start = Schema['LessonStart']
export type Time = Schema['TimeBalance']

export function useWords() {
  return useTranslation('school-lessons', { lng: 'fi' }).t
}

export const secondary =
  'inline-flex min-h-11 min-w-11 items-center justify-center gap-2 rounded-xl border border-border bg-card px-4 py-2 text-base font-medium text-card-foreground hover:bg-muted focus-visible:outline-2 focus-visible:outline-offset-2 disabled:opacity-60'
export const primary =
  'inline-flex min-h-12 min-w-11 items-center justify-center gap-2 rounded-xl bg-primary px-6 py-3 text-base font-semibold text-primary-foreground hover:brightness-95 focus-visible:outline-2 focus-visible:outline-offset-2 disabled:opacity-60'
export const panel = 'rounded-2xl border border-border bg-card text-card-foreground'
export const field =
  'min-h-12 min-w-0 rounded-xl border border-input bg-background px-3 py-2 text-lg text-foreground focus-visible:outline-2 focus-visible:outline-offset-2'

export function inaccessible(error: unknown) {
  return (
    isApiError(error) &&
    ([401, 403, 404].includes(error.status ?? 0) ||
      ['ASSIGNMENT_SCOPE_CHANGED', 'EXERCISE_CHANGED'].includes(error.code))
  )
}

const names: Record<string, string> = {
  '½': 'yksi puolikas',
  '⅓': 'yksi kolmasosa',
  '¼': 'yksi neljäsosa',
  '⅕': 'yksi viidesosa',
  '⅙': 'yksi kuudesosa',
  '⅐': 'yksi seitsemäsosa',
  '⅛': 'yksi kahdeksasosa',
  '⅑': 'yksi yhdeksäsosa',
  '⅒': 'yksi kymmenesosa',
}
export function readMath(value: string) {
  return value
    .replace(/[½⅓¼⅕⅙⅐⅛⅑⅒]/g, symbol => names[symbol])
    .replace(/(\d+)\/(\d+)/g, '$1 jaettuna luvulla $2')
}
