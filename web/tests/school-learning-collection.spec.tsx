import { fireEvent, render, screen, within } from '@testing-library/react'
import { beforeEach, expect, it, vi } from 'vitest'
import { initI18n } from '@/i18n/init'
import { Profile } from '@/features/school-learning/parent/Profile'
import { en } from '@/features/school-learning/parent/messages'

beforeEach(() => {
  initI18n('en').addResourceBundle('en', 'school-family', en, true, true)
})

function openProfile(acceptSave: boolean) {
  let suggestions = true
  const preferences = { age: 10, objective: 'Fractions', diagram: false, english: true }
  const diagram = { event_id: 'diagram', category: 'diagram', occurred_at: '2026-10-10T12:00:00Z' }
  const send = vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, options) => {
    const path = new URL(String(url), window.location.href).pathname.split('/students/emma')[1]
    switch (path) {
      case '':
        return Response.json({
          student_id: 'emma',
          name: 'Emma',
          permissions: ['manage_learning_profile', 'manage_data_retention', 'manage_student_data'],
        })
      case '/preferences':
        return Response.json(preferences)
      case '/controls':
        if (options?.method === 'PUT') {
          if (!acceptSave) return Response.json({}, { status: 409 })
          suggestions = JSON.parse(String(options.body)).suggestions
        }
        return Response.json({ progress: true, suggestions, reasoning: true, retention_days: 30 })
      case '/data':
        return Response.json({ preferences, events: suggestions ? [diagram] : [] })
      case '/diagram':
        return Response.json({ enabled: suggestions })
      default:
        throw new Error('Unexpected parent lookup')
    }
  })
  render(<Profile studentId="emma" />)
  return send
}

function submitCollection() {
  const panel = screen.getByText(en.collection)
  fireEvent.click(panel)
  const controls = within(panel.closest('details')!)
  fireEvent.click(controls.getByLabelText(en.suggestions))
  fireEvent.click(controls.getByRole('button', { name: en.save }))
  return controls
}

it('clears erased suggestions from open views without losing the saved message or other drafts', async () => {
  openProfile(true)
  expect(await screen.findByText(en.proposal)).toBeInTheDocument()
  fireEvent.click(await screen.findByText(en.inspect))
  expect(await screen.findByText(text => text.includes(en.diagramRequest))).toBeInTheDocument()
  fireEvent.change(screen.getByLabelText(en.actualAge), { target: { value: '11' } })
  fireEvent.change(screen.getByLabelText(en.objective), { target: { value: 'Unit fractions' } })
  const controls = submitCollection()
  expect(await controls.findByText(en.saved)).toBeInTheDocument()
  expect(await screen.findByText(en.noRecords)).toBeVisible()
  expect(screen.queryByText(en.proposal)).not.toBeInTheDocument()
  expect(screen.queryByText(text => text.includes(en.diagramRequest))).not.toBeInTheDocument()
  expect(controls.getByLabelText(en.suggestions)).not.toBeChecked()
  expect(controls.getByText(en.saved)).toBeVisible()
  expect(screen.getByLabelText(en.actualAge)).toHaveValue(11)
  expect(screen.getByLabelText(en.objective)).toHaveValue('Unit fractions')
})

it('does not expose preloaded records on the first inspection after a successful save', async () => {
  openProfile(true)
  expect(await screen.findByText(en.proposal)).toBeInTheDocument()
  expect(await screen.findByText(en.inspect)).toBeInTheDocument()
  const controls = submitCollection()
  expect(await controls.findByText(en.saved)).toBeVisible()
  fireEvent.click(await screen.findByText(en.inspect))
  expect(await screen.findByText(en.noRecords)).toBeVisible()
  expect(screen.queryByText(text => text.includes(en.diagramRequest))).not.toBeInTheDocument()
})

it('leaves the stored activity and proposal intact if the settings are rejected', async () => {
  const send = openProfile(false)
  expect(await screen.findByText(en.proposal)).toBeInTheDocument()
  const controls = submitCollection()
  expect(await controls.findByText(en.error)).toBeVisible()
  fireEvent.click(screen.getByText(en.inspect))
  expect(await screen.findByText(text => text.includes(en.diagramRequest))).toBeVisible()
  expect(screen.getByText(en.proposal)).toBeInTheDocument()
  expect(
    send.mock.calls.filter(([url]) =>
      new URL(String(url), window.location.href).pathname.endsWith('/data')
    )
  ).toHaveLength(1)
})
