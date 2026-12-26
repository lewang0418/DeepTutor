import type {
  SchemaSchoolBookReview as Book,
  SchemaAssignmentSelection as Selection,
  SchemaAssignmentGoal as Goal,
  SchemaAssignmentIssue as Issue,
} from '@/contracts/generated/api'
import { parseReferences } from '../textbooks/references'

export type SelectionProblem = { code: Issue['code'] | 'invalidRange'; printed?: number | null }

// A local preview is advisory. Publication re-resolves the selection on the server.
export function selectedMaterial(book: Book, source: Selection, text: string) {
  const ranges = source.ranges?.map(r => r.start + '-' + r.end) ?? []
  const requested = parseReferences([...ranges, text.trim()].filter(Boolean).join(','))
  const selection: Selection = source.whole
    ? { whole: true }
    : {
        whole: false,
        chapters: source.chapters ?? [],
        regions: source.regions ?? [],
        pages: [...new Set([...(source.pages ?? []), ...(requested ?? [])])].sort((a, b) => a - b),
      }
  const issues: SelectionProblem[] = []
  const selected = new Set<number>()
  const concepts = new Set<Goal['concept']>()
  const matches = new Set<string>()
  const chapters = new Set<string>()
  if (!selection.whole && !requested) issues.push({ code: 'invalidRange' })
  if (selection.whole) {
    for (const n of book.missing) issues.push({ code: 'missing', printed: n })
    if (book.imports.some(job => ['queued', 'working', 'retry', 'reconcile'].includes(job.status)))
      issues.push({ code: 'pending' })
  }
  const pages = selection.pages ?? []
  for (const n of pages) {
    const same = book.pages.filter(page => page.content.printed === n)
    if (!same.some(page => page.verified))
      issues.push({ code: same.length ? 'pending' : 'missing', printed: n })
  }
  for (const page of book.pages) {
    const { chapter, printed } = page.content
    const chapterChosen = selection.chapters?.includes(chapter)
    const full = selection.whole || chapterChosen
    if (chapterChosen) chapters.add(chapter)
    if (!page.verified || !printed) {
      if (full) issues.push({ code: 'pending', printed })
      continue
    }
    page.content.regions.forEach((region, index) => {
      const included = selection.regions?.some(
        r => r.page_id === page.page_id && r.revision === page.revision && r.index === index
      )
      if (!full && !pages.includes(printed) && !included) return
      if (included) matches.add(page.page_id + '-' + index)
      selected.add(printed)
      region.concepts.forEach(c => concepts.add(c))
    })
  }
  if (
    chapters.size !== (selection.chapters?.length ?? 0) ||
    matches.size !== (selection.regions?.length ?? 0)
  )
    issues.push({ code: 'source_changed' })
  if (!selected.size && !issues.length) issues.push({ code: 'empty' })
  return {
    selection,
    issues,
    printed: [...selected].sort((a, b) => a - b),
    concepts: [...concepts],
  }
}

export function printSelection(selection?: Selection) {
  return [
    ...(selection?.pages ?? []),
    ...(selection?.ranges ?? []).map(r => r.start + '–' + r.end),
  ].join(', ')
}

export function textbookHref(studentId: string, bookId: string, pageId?: string) {
  const params = new URLSearchParams({ student: studentId, book: bookId })
  if (pageId) params.set('page', pageId)
  return '/school/parent/textbooks?' + params.toString()
}
