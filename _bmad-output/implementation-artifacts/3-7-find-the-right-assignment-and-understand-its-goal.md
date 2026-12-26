# Story 3.7: Find the right assignment and understand its goal

Status: done

## Story

As a learner,
I want to find my assigned work and see the goal, due date and time policy,
So that I know what I am expected to practise.

## Acceptance Criteria

**Given** a published assignment, a private draft and an assignment for a sibling
**When** Emma opens My Assignments or Today
**Then** only her published work appears, with the Finnish goal, deadline, target, textbook, permitted references and time rule matching the parent preview
**And** the task opens its details with one primary action and reveals no model configuration or empty chat prompt.

**Given** an authorised parent and a learner viewing their respective lists
**When** Alex filters by child, subject and status or Emma uses a simple permitted filter and returns from details
**Then** each list retains its filters within the current authorised session
**And** empty results and counts reveal no protected assignments.

**Given** the deadline passes or a new local day begins
**When** Emma reopens the details
**Then** the displayed due date remains consistent with the parent’s selection and the time indicator uses the server balance
**And** a date change alone never changes the assigned pages, mastery evidence or time mode.

_References — FR14–18 · NFR08–09, NFR24 · BR05 · UX-DR3, 47, 51, 82, 104–105, 182, 198, 217–222_

## Tasks / Subtasks

- [x] Offer learner-only published summaries in Today and My Assignments. Retain filters locally, distinguish overdue work and calculate remaining time on the server.
- [x] Check drafts, sibling isolation, local deadlines, parent filters and reopening details.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Follow-up verification

- [x] The learner started from Today, reopened the first confirmed answer in another layout and resumed the correct session. [Verified in Epic 4](school-verification.md#epic-4).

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

Today and My Assignments use the authenticated learner projection. Both show the Finnish goal, deadline, level, textbook, permitted references and time rule. Details request a fresh balance. Overdue work remains available. Filters remain within the current authorised desk.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/domain/learning_time.py`
- `deeptutor/school_learning/application/scoped_sources.py`
- `web/app/(workspace)/school/parent/assignments/page.tsx`
- `web/app/(workspace)/school/assignments/page.tsx`
- `web/features/school-learning/assignments/TodayAssignments.tsx`
- `web/features/school-learning/assignments/MyAssignments.tsx`
- `web/features/school-learning/assignments/ParentAssignments.tsx`
- `web/features/school-learning/assignments/AssignmentFacts.tsx`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`
- `tests/school_learning/test_learning_time.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Checked private drafts, sibling isolation, parent and learner filters, changed child, revoked access, local day rollover and refreshed remaining time. No generic prompt is shown to the child.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
