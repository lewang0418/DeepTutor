'use client'

import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import type { SchemaCollectionPolicy } from '@/contracts/generated/api'
import { schoolGet } from '../api'

export function PrivacyNotice({ language }: { language: 'fi' | 'en' }) {
  const { t: label } = useTranslation('school-family', { lng: language })
  const [details, setDetails] = useState<SchemaCollectionPolicy | null>()
  return (
    <details
      className="text-sm"
      onToggle={event => {
        if (event.currentTarget.open)
          void schoolGet<SchemaCollectionPolicy>('/me/privacy')
            .then(setDetails)
            .catch(() => setDetails(null))
      }}
    >
      <summary className="flex min-h-11 w-fit cursor-pointer items-center font-medium underline underline-offset-4">
        {label('privacy')}
      </summary>
      <p>{label('notice')}</p>
      {details ? (
        <>
          <p>{label('noticeDays', { days: details.retention_days })}</p>
          <ul className="ml-5 list-disc">
            {(['progress', 'reasoning', 'suggestions'] as const).map(key => (
              <li key={key}>
                {label(key)} · {label(details[key] ? 'enabled' : 'disabled')}
              </li>
            ))}
          </ul>
        </>
      ) : (
        <p role="status">{label(details === null ? 'failed' : 'loading')}</p>
      )}
    </details>
  )
}
