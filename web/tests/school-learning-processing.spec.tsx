import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, expect, it, vi } from 'vitest'
import type { SchemaProcessingNotice } from '@/contracts/generated/api'
import { initI18n } from '@/i18n/init'
import { Providers } from '@/features/school-learning/parent/Privacy'
import { en, fi } from '@/features/school-learning/parent/messages'

const path = '/students/emma'
const notice: SchemaProcessingNotice = {
  purpose: 'recognition',
  provider: 'synthetic.invalid',
  approval_token: 'a'.repeat(64),
  enabled: false,
  categories: ['selected_page'],
  retention_days: null,
  deletion: 'contact_provider',
}

beforeEach(() => {
  const i18n = initI18n('en')
  i18n.addResourceBundle('en', 'school-family', en, true, true)
  i18n.addResourceBundle('fi', 'school-family', fi, true, true)
})

it('requires a new review after an outdated approval without retrying it', async () => {
  const send = vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('{}', { status: 409 }))
  const refresh = vi.fn()
  render(<Providers path={path} notices={[notice]} refresh={refresh} />)
  const allow = screen.getByRole('button', { name: /Allow/ })
  expect(screen.queryByText(notice.approval_token!)).not.toBeInTheDocument()
  fireEvent.click(allow)
  expect(await screen.findByRole('alert')).toHaveTextContent(en.processingChanged)
  expect(JSON.parse(String(send.mock.calls[0][1]?.body))).toEqual({
    provider: notice.provider,
    purpose: 'recognition',
    enabled: true,
    approval_token: notice.approval_token,
  })
  expect(allow).toBeDisabled()
  fireEvent.click(screen.getByRole('button', { name: en.refreshProcessing }))
  expect(refresh).toHaveBeenCalledOnce()
  expect(send).toHaveBeenCalledOnce()
})

it('disables an incomplete approval and allows withdrawal without a provider or token', async () => {
  const send = vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('{}'))
  const refresh = vi.fn()
  const pending = { ...notice, approval_token: null }
  const view = render(<Providers path={path} notices={[pending]} refresh={refresh} />)
  expect(screen.getByRole('button', { name: /Allow/ })).toBeDisabled()
  view.rerender(
    <Providers
      path={path}
      notices={[{ ...pending, enabled: true, provider: null }]}
      refresh={refresh}
    />
  )
  fireEvent.click(screen.getByRole('button', { name: /Stop sharing/ }))
  await waitFor(() => expect(refresh).toHaveBeenCalledOnce())
  expect(JSON.parse(String(send.mock.calls[0][1]?.body))).toEqual({
    provider: null,
    purpose: 'recognition',
    enabled: false,
  })
})
