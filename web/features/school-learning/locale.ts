import type { i18n } from 'i18next'
import * as textbooks from './textbooks/messages'
import * as assignments from './assignments/messages'
import * as lessons from './lessons/messages'
import * as mastery from './mastery/messages'
import * as insights from './insights/messages'
import * as rewards from './rewards/messages'
import * as family from './parent/messages'

const resources = {
  'school-family': family,
  'school-rewards': rewards,
  'school-insights': insights,
  'school-mastery': mastery,
  'school-textbooks': textbooks,
  'school-assignments': assignments,
  'school-lessons': lessons,
}

// Keep the large school dictionaries in this route and the workspace locale unchanged.
export function schoolLocale(workspace: i18n, lng: 'fi' | 'en') {
  const local = workspace.cloneInstance({ lng, forkResourceStore: true })
  for (const [namespace, messages] of Object.entries(resources)) {
    local.addResourceBundle('fi', namespace, messages.fi)
    local.addResourceBundle('en', namespace, messages.en)
  }
  return local
}
