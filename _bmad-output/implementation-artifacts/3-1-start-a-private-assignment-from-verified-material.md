# Story 3.1: Start a private assignment from verified material

Status: done

## Story

As a linked parent with assignment permission,
I want to choose a child and verified parts of their textbook,
So that I can prepare exactly the work I intend to assign.

## Acceptance Criteria

**Given** Alex has access to Emma and another learner
**When** he starts an assignment for Emma and selects a book
**Then** only Emma’s authorised books are offered and he can select a whole book, chapter, section, individual page or printed page range
**And** changing the learner clears incompatible selections and rechecks access.

**Given** printed pages 42–49 are verified
**When** Alex chooses that range and also selects page 45
**Then** the preview of the selection counts eight distinct pages and shows their printed references
**And** switching between the Pages and Sections views preserves the intended selection without adding neighbouring content.

**Given** a requested range includes an unverified page 45 or a missing page
**When** Alex reviews the selection
**Then** the editor names the affected page and offers a route back to verification without silently shrinking the range
**And** the draft remains private and ineligible for publication. An empty or reversed range is also invalid.

_References — FR14, FR19 · DR08, DR10 · UX-DR6, 30, 51, 186–188, 219 · DM05–06_

## Tasks / Subtasks

- [x] Resolve a private draft from the active learner and verified book. Deduplicate pages, validate range completeness and keep page and section selectors in sync.
- [x] Check private drafts, invalid ranges, child changes, section boundaries and 42–49 plus page 45.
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

The parent desk is scoped to the current child. A private draft records its selected book, requested material and exact page revisions. Chapter, page, range and region controls share one selection. Missing or pending references link back to textbook review.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/domain/assignment_scope.py`
- `deeptutor/school_learning/storage/migrations/003_assignments.sql`
- `deeptutor/school_learning/application/scoped_sources.py`
- `web/app/(workspace)/school/parent/assignments/page.tsx`
- `web/features/school-learning/assignments/ParentAssignments.tsx`
- `web/features/school-learning/assignments/MaterialPicker.tsx`
- `web/features/school-learning/assignments/AssignmentEditor.tsx`
- `web/features/school-learning/assignments/selection.ts`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`
- `tests/school_learning/test_assignment_scope.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Tested eight distinct pages from 42–49 plus page 45 and verified the handling of missing and pending pages. Changing the learner discards the previous desk. Upgrading a copy of the v2 database preserved an existing book. Restoring the original copy removed v3 tables without losing it.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
