# Story 2.8: Correct and verify an individual source page

Status: done

## Story

As a parent,
I want to compare each candidate with its original and approve corrections,
So that only checked material can be used for learning.

## Acceptance Criteria

**Given** pages 42–49 with page 45 unreadable
**When** Alex retakes only page 45 and reviews the replacement
**Then** pages 42–44 and 46–49 retain their existing IDs, order and verification states
**And** the replacement remains pending until Alex explicitly confirms it.

**Given** a misread printed number, section or fraction with a legible original
**When** Alex corrects the recognised content and verifies the page
**Then** the original is preserved and the corrected revision survives reload
**And** the assignment-source selection contract returns the verified reference and revision. Unresolved pages and superseded revisions are excluded.

**Given** two parent views of the same revision
**When** one changes the source and the other submits stale approval
**Then** the outdated approval is rejected and the latest candidate is shown for review
**And** dependent material for the changed source is invalidated before it can be used again.

_References — FR08, FR11–12 · NFR17–18 · DR08, DR14–15 · UX-DR5, 29, 68, 188, 212, 248 · architecture AV15_

## Tasks / Subtasks

- [x] Require a current revision, confirmed text, references and bounded regions. Preserve initial recognition during edits. Reject stale confirmation and invalidate prior versions on retake.
- [x] Exercise conflicting views, one-page replacement, re-verification and immutable source references.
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

A parent can compare an original with recognized text, correct the printed number, transcribe sections, mark reviewed skills and explicitly verify a current revision. Replacement preserves the page ID and reading order.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/textbooks.py`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/PageEditor.tsx`
- `web/features/school-learning/textbooks/BookReview.tsx`
- `web/features/school-learning/textbooks/TextbookImporter.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`

## Senior Developer Review

Self-review completed on 2026-12-26. Tested two views of the same version, stale approval, idempotent current approval, damaged source data and a one-page retake. A correction always withdraws the old version from future selection.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
