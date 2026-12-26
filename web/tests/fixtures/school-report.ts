import type {
  SchemaSchoolAssignmentProgress,
  SchemaSchoolInsights,
  SchemaSchoolObservation,
} from '../../contracts/generated/api'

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

export const pattern: SchemaSchoolObservation = {
  kind: 'larger_denominator',
  assignment_id: 'textbook',
  objective_id: 'fractions',
  goal: sampleAssignment.objectives[0].goal,
  occurrences: ['2026-11-01T10:00:00Z', '2026-11-03T10:00:00Z', '2026-11-06T10:00:00Z'],
  corrected_at: '2026-11-06T11:00:00Z',
}

export function sampleReport(
  name: string,
  observation = false,
  completed = 6
): SchemaSchoolInsights {
  const student_id = name.toLowerCase()
  const objective = sampleAssignment.objectives[0]
  const latest = {
    assessed_at: pattern.corrected_at!,
    kind: 'explain',
    support: 'independent',
    translated: true,
    correct: true,
    reasoning: true,
    repeated: false,
  } as const
  const initial = pattern.occurrences.map(assessed_at => ({
    ...latest,
    assessed_at,
    translated: false,
    correct: false,
    reasoning: false,
  }))
  const assignment: SchemaSchoolAssignmentProgress = {
    ...sampleAssignment,
    completed,
    title: name + ' · ' + sampleAssignment.title,
    ...(observation
      ? {
          last_activity: pattern.corrected_at,
          objectives: [
            {
              ...objective,
              mastery: {
                ...objective.mastery,
                results: [...initial, latest],
                latest,
                assisted: 0,
                attempted: 4,
                independent_successes: 1,
                reasoned_successes: 1,
              },
            },
          ],
        }
      : {}),
  }
  return {
    student_id,
    name,
    progress: { recording: true, assignments: [assignment] },
    observations: observation ? [pattern] : [],
    can_edit: true,
    can_observe: true,
    sources: [
      { book_id: 'math', page_id: 'folio', revision: 3, objective_id: 'fractions', printed: 42 },
    ],
  }
}
