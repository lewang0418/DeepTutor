# Story 2.7: Identify missing, duplicate and uncertain pages

Status: done

## Story

As a parent,
I want the review grid to identify exactly what needs attention,
So that I can repair a book without checking every page again.

## Acceptance Criteria

**Given** a parent-declared continuous range of 42–49 missing page 45 and a separate intentionally nonconsecutive selection
**When** the system compares recognised pages with each expected selection
**Then** it identifies 45 as missing in the first case
**And** it does not invent a missing-page error for intentionally omitted pages.

**Given** an identical image submitted twice and two different images claiming the same printed number
**When** duplicate detection runs
**Then** both cases offer review without silently overwriting an accepted page
**And** conflicting candidates cannot become newly eligible until resolved.

**Given** deliberately blurred text, a cropped diagram or an unreadable denominator
**When** the parent opens the review grid
**Then** each case identifies the affected thumbnail and uncertain region with a text explanation and correction or recapture action
**And** unresolved content stays out of the verified-source selection service and learning retrieval.

_References — FR10–11 · NFR15, NFR18 · DR15 · UX-DR5, 29, 68, 188, 212, 240, 246 · architecture AV15_

## Tasks / Subtasks

- [x] Compare against explicitly expected printed pages. Surface duplicate images and number conflicts. Preserve the affected region and a correction action for uncertainty.
- [x] Check sparse and contiguous selections, duplicate candidates, illegible numbers and cropped diagrams.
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

Parents can specify continuous or sparse expectations. Independent duplicate image and number checks preserve the accepted source. A marked thumbnail leads to the image with affected regions and explicit correction or retake actions.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/ingestion/documents.py`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/BookReview.tsx`
- `web/features/school-learning/textbooks/PageEditor.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `web/features/school-learning/textbooks/references.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`
- `tests/school_learning/test_book_recognition.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Validated omissions only against the declared selection. Duplicate pending candidates cannot be verified. Unreadable fractions, bad bounds and overlapping regions fail closed. Image quality signals are review aids.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
