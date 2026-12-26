# Story 2.9: Expand a verified book and find pages across sessions

Status: done

## Story

As a parent,
I want to add pages later and find verified material by printed number or section,
So that I can reuse the same book for future assignments.

## Acceptance Criteria

**Given** an existing verified book and a new batch of pages
**When** Alex adds the batch, checks it and returns after a restart
**Then** the same book contains both batches, with existing page IDs, corrections and source references preserved
**And** a failed addition leaves the previous verified set usable.

**Given** verified and pending pages sharing a section name
**When** Alex searches by printed page or section, opens a result and returns
**Then** the shelf retains its filters and identifies each result’s verification status
**And** only verified pages appear in the reusable learning selection. Search results and counts reveal no unauthorised book.

**Given** two reviewed pilot pages supplied as phone photographs and as equivalent PDF pages in isolated test books
**When** Alex verifies and reopens all four representations
**Then** each resolves to the correct printed page and original with matching text, mathematics and diagrams
**And** the test records both formats separately from the 20-page recognition benchmark. Removing the guardian link denies further access to results, previews and original files.

_References — FR07–09, FR12–13 · SC03 · NFR08, NFR15, NFR17, NFR21 · UX-DR5, 217, 219, 221–222 · UJ02_

## Tasks / Subtasks

- [x] Provide filtered search and a verified-only service that reads current corrections. Keep the child and book selection while adding batches.
- [x] Reopen multiple batches in isolated storage. Check new failed imports leave older verified pages available, then revoke access.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Pilot checks (open)

- [ ] The two independently reviewed pilot pages in both formats are pending. Record all four reopened originals separately from the 20-page benchmark.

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

Search retains the query when returning from an individual page. Verified-only selection is separate from the complete parent review. Explicit deep links resolve the selected child, book and page.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/textbooks.py`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/BookReview.tsx`
- `web/features/school-learning/textbooks/PageEditor.tsx`
- `web/features/school-learning/textbooks/Textbooks.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`
- `tests/school_learning/test_book_recognition.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Checked two protected books using a generated photograph and a PDF with a deterministic recognition double, plus failed additions and revocation. Synthetic content checks exercise retrieval and authorization.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
