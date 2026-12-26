import { expect, type Page } from '@playwright/test'
import type { SchemaSchoolAssignmentProgress } from '../../../contracts/generated/api'

import { sourceModuleInventory } from './modules'

export const sampleAssignment: SchemaSchoolAssignmentProgress = {
  assignment_id: 'textbook',
  title: 'Matematiikka 4',
  deadline: '2026-11-18',
  completed: 6,
  total: 6,
  assessed: 1,
  untested: [],
  blocked: false,
  target_met: false,
  last_activity: '2026-11-09T12:15:00Z',
  objectives: [
    {
      objective_id: 'fractions',
      goal: 'Osaan vertailla samankokoisten kokonaisuuksien osia.',
      target: 4,
      needs_practice: true,
      mastery: {
        rubric_version: 1,
        established_at: null,
        level: 0,
        latest: {
          kind: 'familiar',
          correct: true,
          reasoning: null,
          support: 'assisted',
          translated: true,
          assessed_at: '2026-11-09T12:15:00Z',
          repeated: false,
        },
        results: [
          {
            kind: 'familiar',
            correct: true,
            reasoning: null,
            support: 'assisted',
            translated: true,
            assessed_at: '2026-11-09T12:15:00Z',
            repeated: false,
          },
        ],
        attempted: 1,
        correct: 1,
        independent_successes: 0,
        assisted: 1,
        recalls: 0,
        reasoned_successes: 0,
        transfers: 0,
        transfer_attempts: 0,
        reasoned_transfers: 0,
        unresolved: 0,
        corrections: 0,
        early: {
          state: 'untested',
          due_at: '2026-11-11T12:15:00Z',
          count: 0,
          hits: 0,
          delay_seconds: null,
        },
        delayed: { state: 'untested', due_at: null, count: 0, hits: 0, delay_seconds: null },
        day_seven_hits: null,
        teach_back: false,
        teach_back_attempted: false,
        familiar_hits: 0,
        familiar_count: 0,
        due: [],
        practice_kind: 'recall',
      },
    },
  ],
}

export async function setupSchoolReport(
  page: Page,
  portal: 'parent' | 'learner',
  layout: string,
  theme: string
) {
  await page.addInitScript(
    ({ layout, theme }) => {
      localStorage.setItem('deeptutor.ui-layout', layout)
      localStorage.setItem('deeptutor-theme', theme)
    },
    { layout, theme }
  )
  const parent = portal === 'parent'
  const user_id = parent ? 'alex' : 'emma'
  await page.route('**/api/**', route => {
    const path = new URL(route.request().url()).pathname
    const reply = (json: unknown) => route.fulfill({ json })
    switch (path) {
      case '/api/modules':
        return reply(sourceModuleInventory)
      case '/api/auth/status':
        return reply({
          enabled: true,
          authenticated: true,
          user_id,
          username: user_id,
          role: 'user',
          preset: parent ? 'standard' : 'learner',
          ...(parent
            ? {}
            : {
                learning_policy: {
                  age_band: '9-12',
                  locked_persona: 'teacher',
                  allowed_capabilities: ['chat', 'immersive_reading'],
                  default_capability: 'immersive_reading',
                  allowed_surfaces: ['chat', 'reading'],
                },
              }),
        })
      case '/api/settings/ui':
        return reply({ language: 'en', theme, ui_layout: layout })
      case '/api/school/me/access':
        return reply({ portal, user_id, revision: 'initial' })
      case '/api/school/me/today':
        return reply({ assignments: [] })
      case '/api/school/me/progress':
        return reply({ recording: true, assignments: [sampleAssignment] })
      case '/api/school/students':
        return reply([
          {
            student_id: 'emma',
            name: 'Emma',
            permissions: ['view_reports', 'manage_student_data'],
          },
        ])
      case '/api/dashboard/learning-index':
        return reply({
          sources: { mastery: [], books: [], practice: [], watching: [], reading: [] },
          failed: [],
        })
      case '/api/workspaces':
        return reply({ workspaces: [], active_workspace_id: '' })
      case '/api/sessions':
        return reply({ sessions: [] })
      case '/api/system/status':
        return reply({ backend: { status: 'online' } })
      default:
        return route.fulfill({ status: 404, json: {} })
    }
  })
}

export async function checkReportLayout(page: Page) {
  const panel = page.locator('.school-page')
  for (const width of [1440, 820, 390]) {
    await page.setViewportSize({ width, height: 900 })
    for (const zoom of ['100%', '200%']) {
      await page.locator('html').evaluate((node, size) => {
        node.style.fontSize = size
      }, zoom)
      await expect
        .poll(() => panel.evaluate(node => node.scrollWidth - node.clientWidth), {
          message: `Panel reflows at ${width}px, ${zoom} type`,
        })
        .toBeLessThanOrEqual(1)
      await expect
        .poll(() =>
          panel.locator(':is(button,summary,a):visible').evaluateAll(nodes =>
            nodes
              .filter(node => {
                const box = node.getBoundingClientRect()
                return box.width < 44 || box.height < 44
              })
              .map(node => node.textContent)
          )
        )
        .toEqual([])
    }
  }
}
