# Story 3.5: Keep every school request within the selected material

Status: done

## Story

As a parent,
I want the same textbook limits to apply to every learning operation,
So that Emma cannot receive material I excluded.

## Acceptance Criteria

**Given** a verified PDF with assigned pages 42–43 and an excluded neighbouring page 44
**When** a synthetic consumer requests search, generation, explanation, hints, feedback, translation or source inspection
**Then** the server resolves the permitted revisions from the assignment and supplies no content or source links from page 44
**And** an altered client page list or permission to read the underlying book cannot expand the assignment.

**Given** two sections share one printed page and only one section is selected
**When** the source resolver prepares a preview, retrieval result or provider payload
**Then** only the selected text and permitted visual regions are included
**And** the request fails closed when the boundary cannot be verified. No complete source PDF is sent as a fallback.

**Given** a selected source revision becomes unverified, superseded or inaccessible
**When** a consumer requests it again
**Then** the resolver withholds stale content before display or external dispatch and returns an actionable review state
**And** the same tests pass for cached references and for all three time modes.

_References — FR14, FR19–20 · NFR08, NFR10, NFR17–18 · SC10, DR08, DR10, DR14 · UX-DR51, 109, 173, 222 · architecture AV02–04, AV15. Extend the material-level policy in deeptutor/multi_user/learning_access.py with school-specific scope checks._

## Tasks / Subtasks

- [x] Provide a common resolver that revalidates the published assignment, page revision and selected regions before returning content for each consumer. Withhold unresolvable output.
- [x] Test excluded pages and sections, revoked revisions, altered IDs and all time modes.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Follow-up verification

- [x] Synthetic HTTP and WebSocket tests checked the excluded neighbouring PDF page at answer, hint, feedback, translation and replay boundaries. [Verified in Epic 5](school-verification.md#epic-5).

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

The common resolver checks the learner, current publishing relationship, assignment revision, permitted page IDs, current verification, source digest and approved region coordinates before returning text or image content. An objective maps to its specific reviewed regions. Whole-book assignments retain their approved snapshot when a book grows.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/application/scoped_sources.py`
- `deeptutor/school_learning/domain/assignment_scope.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `web/features/school-learning/assignments/SourceViewer.tsx`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`
- `tests/school_learning/test_assignment_scope.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Tested individual section crops, all three time modes, superseded pages, changed links, damaged assets, malformed regions and direct requests for excluded content. The SQL query now selects only authorised page IDs. A damaged neighbouring page cannot prevent access to the selected material.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
