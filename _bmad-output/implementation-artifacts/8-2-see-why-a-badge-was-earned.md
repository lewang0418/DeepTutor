# Story 8.2: See why a badge was earned

Status: done

## Story

As a learner,
I want each achievement to name something I did,
So that I can connect a badge to a skill I learned.

## Acceptance Criteria

**Given** a labelled error puzzle and a verified correction explaining equal wholes
**When** Emma opens Achievements
**Then** one “Perustelin korjaukseni” badge names the objective and explains the correction in Finnish without adding XP
**And** the label remains understandable without colour and is announced by a screen reader.

**Given** a correction without supporting reasoning or an unresolved assessment
**When** the same badge rule runs
**Then** no explained-correction badge is granted
**And** a later validated explanation in words or a drawing qualifies once. Replay and a second explained puzzle on the same objective leave exactly one badge for this learner and objective.

**Given** Emma and a sibling on a shared tablet
**When** the signed-in learner changes
**Then** only the current learner’s authorised achievements remain visible
**And** a copied badge URL cannot expose another learner’s record or source material.

_References — FR40, FR42 · BR02 · NFR08, NFR20, NFR22 · UX-DR48, 65, 91, 144, 240_

## Tasks / Subtasks

- [x] Check a labelled correction, missing reasoning, ambiguous grading, a second puzzle and a sibling switch.
- [x] Grant one badge for a validated explanation on a labelled puzzle. The badge grants no XP.
- [x] Give the badge a Finnish text label, an objective and an accessible reason.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Use the verified reasoning result from Story 4.8. Restrict retrieval to the authenticated learner. See [Story 8.1](8-1-earn-xp-once-for-a-demonstrated-improvement.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/rewards/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-82-see-why-a-badge-was-earned) and [acceptance rules](../planning-artifacts/prd.md#engagement-and-motivation)
- [Architecture decisions AV02–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace journeys](../planning-artifacts/ux-design-specification.md#user-journey-flows) and [project rules](../project-context.md)
- [SQLite conflict handling](https://sqlite.org/lang_upsert.html), [React effect cleanup](https://react.dev/reference/react/useEffect), [Next search parameters](https://nextjs.org/docs/app/api-reference/functions/use-search-params)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- `uv run --no-sync python -m pytest -q tests/school_learning/outcomes deeptutor/learning/tests/{test_scheduler,test_mastery_state_integrity}.py` passed 128 cases, including 71 school cases. Signed TestClient requests exercised a synthetic verified textbook, lesson responses, retries, parental matches, all five levels, both awards and delayed checks against the isolated school store.
- Scoped Ruff and mypy passed. Web ESLint, TypeScript, dependency checks and 20 targeted Vitest cases passed against locally generated contracts.
- Fourteen Chromium scenarios passed in `school-{mastery,insights,rewards}.audit.ts` with synthetic API responses. The five achievement scenarios covered keyboard navigation, 390/820/1440px reflow at 100% and 200% root text, reduced motion, changing learners, unavailable awards and a lesson through Finish with a strict limit on reopen.

### Completion Notes List

A labelled puzzle requires a verified correct comparison and explanation. Its first qualifying answer or later correction receives one Finnish badge on that skill with no points. The personal Achievements route shows the objective, description and award date without source material.

The integrated branch registers the router and Finnish and English messages, regenerates the API contracts and displays recognition and the award summary in the lesson. Signed requests, a production web build and an isolated upgrade exercised the complete path. The [pilot checklist](school-pilot-checks.md) keeps the physical tablet, screen reader and Finnish family observations open. No external model or real student data was used.

### File List

- `_bmad-output/implementation-artifacts/8-2-see-why-a-badge-was-earned.md`
- `deeptutor/api/routers/school_learning/rewards.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/application/rewards.py`
- `deeptutor/school_learning/contracts/rewards.py`
- `deeptutor/school_learning/domain/rewards.py`
- `deeptutor/school_learning/storage/migrations/008_rewards.sql`
- `deeptutor/school_learning/storage/rewards.py`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_end_to_end.py`
- `tests/school_learning/outcomes/test_rewards.py`
- `web/app/(workspace)/school/achievements/page.tsx`
- `web/features/school-learning/mastery/DueReviews.tsx`
- `web/features/school-learning/rewards/Achievements.tsx`
- `web/features/school-learning/rewards/Recognition.tsx`
- `web/features/school-learning/rewards/messages.ts`
- `web/tests/e2e/school-rewards.audit.ts`
- `web/tests/fixtures/school-achievements.ts`
- `web/tests/school-rewards.spec.tsx`
- `deeptutor/api/routers/school_learning/__init__.py`
- `deeptutor/school_learning/application/scoped_sources.py`
- `deeptutor/school_learning/mastery.py`
- `deeptutor/school_learning/recovery/policy.py`
- `deeptutor/school_learning/recovery/__init__.py`
- `tests/school_learning/integration/test_award_recovery.py`
- `tests/school_learning/outcomes/test_retention.py`
- `web/features/school-learning/locale.ts`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/tests/school-learning-exercise.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Checked unsupported claims, unresolved assessments, missing original attempts, repeated puzzles, corrections and expiry. The route derives the learner from authentication and rejects a supplied student selector. Browser checks switched siblings on a copied route and verified that old responses and descriptions disappeared.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 8.2 for the Grade 4 pilot.

### Integration review · 2026-12-27

Integration covered the signed lesson, award history and account changes, along with retry, concurrent delivery, expiry and recovery. A corrected response with maths help can supply the earlier assisted success. Only a distinct first independent response can qualify for XP. A labelled error puzzle earns a badge for valid reasoning and never adds XP. The isolated browser, migration and timing checks are recorded below. Device and family observations remain open.

[Integration results](school-verification.md#epic-8) · [Open pilot checks](school-pilot-checks.md)
