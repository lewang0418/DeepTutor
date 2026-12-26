# Story 2.2: Photograph and preview one physical textbook page

Status: done

## Story

As a parent using a phone browser,
I want to preview and retake one photograph before accepting it,
So that a poor capture never becomes my source page.

## Acceptance Criteria

**Given** a supported phone on the secure household site and an authorised empty book
**When** Alex photographs page 42, previews it, retakes it and confirms the replacement
**Then** only the accepted image is submitted and the original can be reopened in the parent review view
**And** it remains unverified and unavailable to learning until explicitly verified.

**Given** camera access is denied or capture is cancelled
**When** Alex returns to the importer
**Then** the book remains selected, no page is added and the interface offers retry or an existing image file
**And** the interface never claims the cancelled capture was saved.

**Given** a corrupt, unsupported or oversized file
**When** the server validates its content, format and configured size limit
**Then** the upload fails with a safe explanation and no usable asset is created
**And** no provider receives the rejected file or any unaccepted preview.

_References — FR08 · WA05, WA10 · AS21–22 · UX-DR28, 56, 67, 187, 246, 250. Evaluate the existing camera input in web/components/chat/home/ChatComposer.tsx without importing the chat UI._

## Tasks / Subtasks

- [x] Add a camera input and image picker with private browser preview and explicit confirmation. Validate file signature, bytes and pixel limits before recognition or page publication. Preserve only authorised assets.
- [x] Check cancel, unsupported input, delayed previews, retake, image reopening and provider isolation.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Pilot checks (open)

- [ ] A secure physical phone camera trial including permission denial, retake and reopen still requires a participating household.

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

Used a native rear-camera file input with an existing-file alternative. A preview stays local until the parent confirms. The worker validates actual bytes and image dimensions before recognition.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/ingestion/documents.py`
- `deeptutor/school_learning/jobs/imports.py`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/TextbookImporter.tsx`
- `web/features/school-learning/textbooks/PageEditor.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`
- `tests/school_learning/test_book_recognition.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Delayed and failed previews now disable confirmation. Staging uses generated private filenames and a collision cannot remove a previous upload. No chat composer or general file-serving route is used.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
