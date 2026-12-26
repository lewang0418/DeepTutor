# Story 3.9: Narrow a published assignment without exposing old material

Status: done

## Story

As an authorised parent,
I want to revise a published assignment safely,
So that Emma’s next action reflects the current scope even on an already-open device.

## Acceptance Criteria

**Given** an assignment covering pages 42–49
**When** Alex previews and confirms a reduction to pages 42–43
**Then** the server advances the scope version and subsequent requests see only those two pages
**And** cancelling the change preserves the previous version and selection.

**Given** a device previously opened page 45 and a synthetic replay contains content from that page
**When** Emma refreshes, reconnects, uses Back or asks to resume after the reduction
**Then** the viewer clears inaccessible material and further protected reads, cached responses, replay and queued provider dispatches exclude page 45
**And** the current assignment can reopen within its new scope without resetting already-consumed time.

**Given** two authorised editors opened the same revision
**When** the second saves after the first committed a change
**Then** the stale write receives an HTTP 409 conflict and a reload path
**And** the newer revision remains intact. A revoked editor is denied before any current details are disclosed.

_References — FR14–15, FR19–20 · NFR08–10, NFR14, NFR18, NFR24 · SC10 · UX-DR109, 173, 187, 190, 198, 205, 262 · API13–14, DI03–04_

## Tasks / Subtasks

- [x] Preview and confirm a strict subset against the current published version. Advance the scope without clearing elapsed practice time.
- [x] Check cancelled edits, stale concurrent updates, blocked source requests, revocation and active views.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Follow-up verification

- [x] Narrowing revoked the saved assignment version, stale work and help replay. A late synthetic generation response could not advance the expired exercise. [Verified in Epic 5](school-verification.md#epic-5).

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

A parent can preview a strict subset and cancel or confirm. The server increments the scope version and settles active intervals without resetting daily totals or changing objective IDs. A narrower scope can still be approved after disabling optional English. Active viewers revalidate on focus, navigation, reconnect and a five-second interval.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/application/scoped_sources.py`
- `deeptutor/school_learning/domain/assignment_scope.py`
- `deeptutor/school_learning/domain/learning_time.py`
- `web/app/(workspace)/school/parent/assignments/page.tsx`
- `web/features/school-learning/assignments/AssignmentEditor.tsx`
- `web/features/school-learning/assignments/ParentAssignments.tsx`
- `web/features/school-learning/assignments/MaterialPicker.tsx`
- `web/features/school-learning/assignments/SourceViewer.tsx`
- `web/features/school-learning/assignments/TodayAssignments.tsx`
- `web/features/school-learning/assignments/useLearningTime.ts`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`
- `tests/school_learning/test_assignment_scope.py`
- `tests/school_learning/test_learning_time.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Tested a reduction from 42–49 to 42–43 after page 45 was opened, rejecting a prior version and the excluded page. Competing editors cannot overwrite the winner. A revoked editor receives no details. Confirming twice does not charge or publish twice.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
