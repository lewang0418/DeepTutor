# Story 6.3: Demonstrate application on familiar and unfamiliar problems

Status: done

## Story

As a learner,
I want to see whether I can use a concept in new situations,
So that my progress reflects more than memorised answers.

## Acceptance Criteria

**Given** Level 2 and three successful familiar problems
**When** the latest-four assessment is evaluated before and after the fourth distinct problem
**Then** no award occurs before four and at least three independent correct first responses in that window establish Level 3 Apply
**And** a translated correct answer, one assisted correct answer and two independent correct answers qualify while two assisted answers do not.

**Given** Level 3 and two distinct unfamiliar applications
**When** Emma solves both independently with valid reasoning on each
**Then** Level 4 Advanced is established
**And** one unexplained response or two attempts on the same item are insufficient.

**Given** an explanation identifies that loaf sizes are unknown
**When** the unfamiliar application is reviewed
**Then** reasoning and unfamiliar transfer are recorded separately
**And** a replay or later isolated error cannot erase the highest demonstrated level and the latest result remains visible.

_References — FR34–36 · ML1–4, ML6 · BR04 · NFR20 · UX-DR45, 77, 90, 110, 132_

## Tasks / Subtasks

- [x] Test four-problem windows below and at qualification with varying assistance. Check unfamiliar reasoning, duplicates and later errors.
- [x] Count independent successes on the latest four different familiar problems and require valid reasoning on two unfamiliar ones. Retain the best demonstrated level on later difficulty.
- [x] Expose task type, independence, reasoning and latest outcome separately.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Use stable problem identities from Story 5.5. Replaying a request or attaching a correction cannot supply another success. See [Story 6.2](6-2-see-the-difference-between-remembering-and-understanding.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/mastery/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-63-demonstrate-application-on-familiar-and-unfamiliar-problems) and [acceptance rules](../planning-artifacts/prd.md#knowledge-mastery-and-retention)
- [Architecture decisions AV02–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace journeys](../planning-artifacts/ux-design-specification.md#user-journey-flows) and [project rules](../project-context.md)
- [SQLite conflict handling](https://sqlite.org/lang_upsert.html), [React effect cleanup](https://react.dev/reference/react/useEffect), [Next search parameters](https://nextjs.org/docs/app/api-reference/functions/use-search-params)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- `uv run --no-sync python -m pytest -q tests/school_learning/outcomes deeptutor/learning/tests/{test_scheduler,test_mastery_state_integrity}.py` passed 90 tests, including 33 focused outcome tests.
- Scoped Ruff and mypy passed. Web ESLint, TypeScript, dependency checks and eight Vitest tests passed against locally generated contracts.
- `school-mastery.audit.ts` passed five Chromium cases with fixture APIs, including both layouts and themes, 390/820/1440px widths, 100% and 200% root text, keyboard operation and 44px controls.

### Completion Notes List

The latest four distinct familiar problems must include three independent successes. Two fresh unfamiliar successes with verified reasoning after Level 3 demonstrate transfer. The latest result and highest level are retained independently.

Signed synthetic households used the family router, isolated storage and guardian links. The assignment, clock and lesson fixtures exercised the shared interfaces. The lesson hooks, Today links, route index, translations, cleanup and contracts were connected during integration. Educational review and observed family results are open release checks.

### File List

- `_bmad-output/implementation-artifacts/6-3-demonstrate-application-on-familiar-and-unfamiliar-problems.md`
- `deeptutor/api/routers/school_learning/mastery.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/contracts/mastery.py`
- `deeptutor/school_learning/domain/evidence.py`
- `deeptutor/school_learning/domain/mastery.py`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_outcome_routes.py`
- `tests/school_learning/outcomes/test_rubric.py`
- `web/features/school-learning/mastery/MasteryIndicator.tsx`
- `web/features/school-learning/mastery/messages.ts`
- `web/features/school-learning/mastery/usePrivateReport.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-mastery.audit.ts`
- `web/tests/school-mastery.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Separated the count of unfamiliar attempts from verified reasoning and the subset eligible for advancement. The four-problem tests include translated, supported, duplicate and late unsuccessful attempts.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 6.3 for the Grade 4 pilot.

### Integration review · 2026-12-27

Independent integration review covered current and revoked authority, evidence thresholds, recovery and browser behaviour. The controlled time checks use synthetic data. Educational and device checks remain open.

[Integration results](school-verification.md#epic-6) · [Open pilot checks](school-pilot-checks.md)
