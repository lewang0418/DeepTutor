import { initI18n } from '@/i18n/init'
import { schoolLocale } from '@/features/school-learning/locale'
import { categoryForPath } from '@/lib/navigation'
import { expect, it } from 'vitest'
import { mayLoadToday } from '@/features/school-learning/access'
import { sourceModuleInventory } from './e2e/fixtures/modules'

const learner = { enabled: true, authenticated: true, role: 'user', preset: 'learner' } as const
const { modules } = sourceModuleInventory

it('requires both a learner and an explicitly enabled school module', () => {
  expect(mayLoadToday(learner, modules)).toBe(true)
  for (const status of [
    null,
    { ...learner, enabled: false },
    { ...learner, authenticated: false },
    { ...learner, preset: 'standard' as const },
    { ...learner, role: 'admin' },
  ]) {
    expect(mayLoadToday(status, modules)).toBe(false)
  }
  expect(mayLoadToday(learner, [])).toBe(false)
  for (const flag of ['installed', 'enabled']) {
    expect(
      mayLoadToday(
        learner,
        modules.map(m => ({ ...m, [flag]: false }))
      )
    ).toBe(false)
  }
})

it('keeps Today under Learning without capturing unrelated URLs', () => {
  expect(categoryForPath('/school')).toBe('learning')
  expect(categoryForPath('/school/today')).toBe('learning')
  expect(categoryForPath('/schoolwork')).toBe('home')
})

it('provides both languages for every key in the school namespace', () => {
  const i18n = initI18n()
  for (const language of ['fi', 'en']) {
    const resources = i18n.getResourceBundle(language, 'school')
    expect(Object.keys(resources).sort()).toEqual([
      'empty',
      'language',
      'loading',
      'title',
      'today',
      'unavailable',
    ])
    for (const value of Object.values(resources)) expect(value).toMatch(/\S/)
  }
})

it('loads school dictionaries only for the school route and isolates portal languages', async () => {
  const workspace = initI18n('en')
  const original = workspace.language
  expect(workspace.hasResourceBundle('fi', 'school-lessons')).toBe(false)
  const student = schoolLocale(workspace, 'fi')
  const adult = schoolLocale(workspace, 'en')
  expect(student.getFixedT(null, 'school-lessons')('start')).toBe('Aloita')
  expect(adult.getFixedT(null, 'school-lessons')('start')).toBe('Start')
  await adult.changeLanguage('fi')
  expect(adult.getFixedT(null, 'school-lessons')('start')).toBe('Aloita')
  expect(workspace.language).toBe(original)
  expect(workspace.hasResourceBundle('fi', 'school-lessons')).toBe(false)
})
