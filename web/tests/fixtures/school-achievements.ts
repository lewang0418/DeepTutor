import type { SchemaSchoolAchievements } from '../../contracts/generated/api'

export const sampleAwards: SchemaSchoolAchievements = {
  recording: true,
  total_xp: 10,
  awards: [
    {
      objective_id: 'parts',
      goal: 'Osaan verrata yksikkömurtolukuja.',
      kind: 'correction',
      xp: 0,
      earned_at: '2026-11-06T11:00:00Z',
    },
    {
      objective_id: 'parts',
      goal: 'Osaan verrata yksikkömurtolukuja.',
      kind: 'improvement',
      xp: 10,
      earned_at: '2026-11-03T11:00:00Z',
    },
  ],
}
