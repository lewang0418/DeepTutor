# Story 3.2: Set the learning objective, target and deadline

Status: done

## Story

As Emma’s parent,
I want to describe the skill to practise and select the expected level and due date,
So that Emma can understand the goal and I can review what I asked her to learn.

## Acceptance Criteria

**Given** a draft for Emma with verified fractions material
**When** Alex enters a matching objective and chooses a Friday deadline
**Then** the saved draft presents the same local calendar date and a Finnish child-readable goal naming an observable skill
**And** Alex can reopen and edit it without reselecting the material.

**Given** the approved five-level rubric
**When** Alex saves each target in turn
**Then** the editor round-trips Remember, Understand, Apply, Advanced and Deep mastery as levels 1–5 with their corresponding outcomes
**And** changing a goal creates no evidence or awarded level. The target and any untested status remain distinct.

**Given** a missing objective, an invalid date, an unsupported level or an objective outside the selected material
**When** Alex requests a readiness check
**Then** the draft cannot advance as valid and the relevant field explains what needs correction
**And** valid entries are preserved. An unresolved source match requires review before publication.

_References — FR15–16, FR19 · BR05 · NFR20 · UX-DR6, 31, 82, 110, 183–187, 191 · DM07_

## Tasks / Subtasks

- [x] Bind goals to the reviewed Grade 4 concept on selected source revisions. Persist a calendar date, objective ID and one of five targets per objective.
- [x] Check target and date round trips, mismatched concept rejection, stale edits and absence of academic side effects.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Follow-up verification

- [x] A signed learner saw the untested or current result beside the chosen level-5 target. Two assignments from the same book retained their separate dates and goals. [Verified in Epic 6](school-verification.md#epic-6).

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

Parents select Finnish goals that describe an observable skill. Supported Grade 4 choices are comparing unit fractions and recognising equivalent fractions. Both can be selected when the verified material covers them. The deadline stays a local date. The selected level remains a target and publication creates a stable ID for each objective.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/domain/assignment_scope.py`
- `web/app/(workspace)/school/parent/assignments/page.tsx`
- `web/features/school-learning/assignments/AssignmentEditor.tsx`
- `web/features/school-learning/assignments/AssignmentFacts.tsx`
- `web/features/school-learning/assignments/selection.ts`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`
- `tests/school_learning/test_assignment_scope.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Round-tripped all five levels and the Friday deadline. Rejected unsupported goals, absent concepts, a nonexistent date, stale writes and unsupported levels. No goal setter writes an academic outcome.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
