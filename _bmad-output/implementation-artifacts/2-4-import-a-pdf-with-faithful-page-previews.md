# Story 2.4: Import a PDF with faithful page previews

Status: done

## Story

As a linked parent,
I want to import a PDF while keeping original pages intact,
So that I can check Finnish instructions, formulas and diagrams in context.

## Acceptance Criteria

**Given** a PDF with front matter and two reviewed mathematics pages
**When** Alex imports it into the selected book
**Then** each source page has a distinct stable locator and opens the corresponding original page
**And** previews preserve Finnish characters, fraction symbols and diagram relationships without treating the PDF position as a confirmed printed number.

**Given** an image-only PDF page
**When** no text layer can be extracted
**Then** the original image remains visible and the page is marked as needing recognition or review
**And** an empty extraction cannot count as a verified page.

**Given** a malformed or inaccessible PDF
**When** the importer cannot read it safely
**Then** Alex sees an actionable failure and can retry with a replacement file
**And** previously accepted pages remain unchanged and no partial result becomes eligible for learning.

_References — FR07, FR10 · NFR17 · DR14–15 · UX-DR28, 67, 181, 187. Evaluate physical page locators in deeptutor/reading/extract.py and rendering in web/components/reading/PdfPage.tsx through the optional reading integration._

## Tasks / Subtasks

- [x] Use PyMuPDF in an isolated worker with one-based physical locators and per-page PNG output. Preserve pages with no text. Keep the parent PDF private.
- [x] Check an offset printed number, a diagram, a scanned page, corrupt input and no partial eligibility.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Pilot checks (open)

- [ ] A reviewer must compare the original diagrams and mathematics on the pilot material.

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

Used the existing PyMuPDF and isolated worker with one-based physical locators, per-page raster previews, bounded dimensions, a page count limit and a render byte budget. The browser never receives an unrestricted PDF.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/ingestion/documents.py`
- `deeptutor/school_learning/jobs/imports.py`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/TextbookImporter.tsx`
- `web/features/school-learning/textbooks/BookReview.tsx`
- `web/features/school-learning/textbooks/PageEditor.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`
- `tests/school_learning/test_book_recognition.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Checked synthetic front matter, printed 42 at position 5, Finnish text and mathematics, a scanned page, corrupt input and a password-protected document. A malformed import cannot partially commit page rows.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
