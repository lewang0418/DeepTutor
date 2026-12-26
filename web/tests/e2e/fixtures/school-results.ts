import { expect, type Page } from '@playwright/test'
import { sampleAssignment } from '../../fixtures/school-report'

import { sourceModuleInventory } from './modules'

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
