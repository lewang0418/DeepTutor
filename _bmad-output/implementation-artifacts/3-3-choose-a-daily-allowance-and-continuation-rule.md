# Story 3.3: Choose a daily allowance and continuation rule

Status: done

## Story

As a parent with learning-time permission,
I want to choose how long Emma practises each day and what happens at the limit,
So that time controls reflect our family’s routine.

## Acceptance Criteria

**Given** Emma has a 15-minute preference
**When** Alex opens the time section
**Then** it shows the inherited allowance, distinguishes it from the deadline and explains all three time modes
**And** a missing mode requires a choice. Changing the assignment leaves the underlying profile unchanged.

**Given** strict, flexible and limited-extension modes
**When** Alex saves and reloads each configuration
**Then** the stored duration is 900 seconds for 15 minutes, with a separate 300-second maximum extension only when five additional minutes were chosen
**And** switching away from limited extension removes any active extension. Content scope stays strict for every mode.

**Given** a zero or negative duration, a missing or non-positive limited extension, or a caller lacking time permission
**When** the update reaches the server
**Then** invalid settings receive field errors and unauthorised changes are denied
**And** the last valid time policy remains unchanged.

_References — FR17–18 · DR26 · UX-DR27, 31, 47, 112, 183–187 · GP02, AR10_

## Tasks / Subtasks

- [x] Inherit duration independently of the explicit strict, flexible or limited-extension policy. Require the separate time permission when setting or changing a budget.
- [x] Validate all modes and extension amounts, including invalid or ungranted changes.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Dev Notes

Epic 2 supplies revisioned pages from a protected import job. Resolve every selection from those rows. Keep the existing authenticated workspace, both layouts and the module boundary established by Story 1.1. Use FastAPI and Pydantic 2 in the existing school router, short transactions in the school database and 409 for conflicting writes. Check the current guardian link before exposing any text or file. Keep protected responses private and uncacheable. Use isolated synthetic accounts and no live provider calls during automation.

### Project Structure Notes

Keep the router in `deeptutor/api/routers/school_learning/assignments.py`, domain and storage code under `deeptutor/school_learning`, and interactive controls in `web/features/school-learning/assignments`. Keep route files thin. Use the existing API transport, generated schema, i18next resources and semantic workspace tokens. Check narrow, medium and wide layouts with 200% root text and keyboard focus. Account changes must discard protected state.

### References

- [Epic 3](../planning-artifacts/epics.md) and [PRD verification criteria](../planning-artifacts/prd.md#pilot-review-protocol)
- [Architecture and interface decisions](../planning-artifacts/architecture.md#validation-issues-addressed), [UX journeys](../planning-artifacts/ux-design-specification.md) and [project conventions](../project-context.md)
- [Next.js URL state](https://nextjs.org/docs/app/api-reference/functions/use-search-params), [PyMuPDF rendering](https://pymupdf.readthedocs.io/en/latest/recipes-images.html) and [FastAPI uploads](https://fastapi.tiangolo.com/tutorial/request-files/)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated textbook and assignment suites passed 69 Python tests, including 37 for Epic 3. Five upstream warnings remain. These tests used temporary SQLite stores, synthetic inputs and the authenticated API.
- The focused Vitest suites passed 19 tests, including nine for assignments. Eight Chromium Playwright journeys passed with mocked APIs. Four assignment journeys covered classic and modern layouts, light and dark themes, keyboard input, touch targets, narrow to wide screens and 200% root text.
- Focused Ruff, mypy with imported packages skipped, Prettier, ESLint, TypeScript, dependency boundaries and the localization checks passed.

### Completion Notes List

The daily preference pre-fills minutes. Parents must choose a rule, and setting or changing an allowance requires separate time permission. The service stores durations in seconds. A limited extension is a separate positive amount that is cleared in other modes.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/domain/learning_time.py`
- `deeptutor/school_learning/storage/migrations/003_assignments.sql`
- `web/app/(workspace)/school/parent/assignments/page.tsx`
- `web/features/school-learning/assignments/AssignmentEditor.tsx`
- `web/features/school-learning/assignments/AssignmentFacts.tsx`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`
- `tests/school_learning/test_learning_time.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Tested a 15-minute base, five-minute extension, explicit choice with no initial mode, changes by a parent without time permission, invalid durations and persistence of the original profile.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
