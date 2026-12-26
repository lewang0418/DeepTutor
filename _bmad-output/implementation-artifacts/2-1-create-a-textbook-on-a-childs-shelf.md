# Story 2.1: Create a textbook on a child’s shelf

Status: done

## Story

As a linked parent,
I want to organise a book by child, grade and subject,
So that I can return to the right material as the school year progresses.

## Acceptance Criteria

**Given** Alex has material management permission for Emma and her shelf is empty
**When** he opens Textbooks and creates Matematiikka 4 for Grade 4 mathematics
**Then** the empty view guides him to create the book and its card shows the title, grade, subject and zero verified pages
**And** the same book ID and metadata remain after signing out and back in.

**Given** Alex manages two children with identically titled books
**When** he switches the selected child and filters by grade and subject
**Then** only the matching child’s books appear
**And** a parent without access cannot discover either book by listing, filter counts or a direct ID.

**Given** a required subject is missing
**When** Alex saves the form
**Then** the invalid field receives an accessible error and no record is created
**And** the entered title and selected learner remain available for correction.

_References — FR13 · DR04 · UX-DR16, 183–187, 191, 210, 217, 222 · DM01_

## Tasks / Subtasks

- [x] Create a child-scoped shelf and validated Grade 4 mathematics metadata under assign_materials. Keep title, edition and id across reload. Filter on the authorised child, grade and subject.
- [x] Exercise matching titles across two siblings, empty shelves, invalid input and denied access.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Dev Notes

Epic 1 supplies parent authority, current links, protected storage and purpose-specific processing permissions. Keep the existing authenticated workspace, both layouts and the module boundary established by Story 1.1. Use FastAPI and Pydantic 2 in the existing school router, short transactions in the school database and 409 for conflicting writes. Check the current guardian link before exposing any text or file. Keep protected responses private and uncacheable. Use isolated synthetic accounts and no live provider calls during automation.

### Project Structure Notes

Keep the router in `deeptutor/api/routers/school_learning/textbooks.py`, domain and storage code under `deeptutor/school_learning`, and interactive controls in `web/features/school-learning/textbooks`. Keep route files thin. Use the existing API transport, generated schema, i18next resources and semantic workspace tokens. Check narrow, medium and wide layouts with 200% root text and keyboard focus. Account changes must discard protected state.

### References

- [Epic 2](../planning-artifacts/epics.md) and [PRD verification criteria](../planning-artifacts/prd.md#pilot-review-protocol)
- [Architecture and interface decisions](../planning-artifacts/architecture.md#validation-issues-addressed), [UX journeys](../planning-artifacts/ux-design-specification.md) and [project conventions](../project-context.md)
- [Next.js URL state](https://nextjs.org/docs/app/api-reference/functions/use-search-params), [PyMuPDF rendering](https://pymupdf.readthedocs.io/en/latest/recipes-images.html) and [FastAPI uploads](https://fastapi.tiangolo.com/tutorial/request-files/)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated Epic 2 suite passed 32 tests with five upstream deprecation warnings. It used temporary SQLite stores, synthetic inputs and provider doubles.
- The focused Vitest suite passed 10 tests. Four Chromium Playwright journeys passed with mocked APIs in classic and modern layouts, light and dark themes. Checks included keyboard input, touch target size, viewport rotation and 200% root text.
- Ruff, focused mypy with imported packages skipped, Prettier, targeted ESLint, TypeScript, dependency boundaries and the localization checks passed.

### Completion Notes List

Created a child selector and empty shelf with Grade 4 mathematics filters. Titles and editions stay in protected storage. A failed submission returns focus to the invalid field and keeps the entered title.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/storage/migrations/002_textbooks.sql`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/MaterialParent.tsx`
- `web/features/school-learning/textbooks/NewBook.tsx`
- `web/features/school-learning/textbooks/Textbooks.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`

## Senior Developer Review

Self-review completed on 2026-12-26. The migration test starts from an isolated v1 database, blocks online upgrade, applies the migration to a verified copy, checks integrity and restores the v1 backup. Explicit student IDs never fall back to another child.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
