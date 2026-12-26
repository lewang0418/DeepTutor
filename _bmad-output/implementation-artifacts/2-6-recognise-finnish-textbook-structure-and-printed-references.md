# Story 2.6: Recognise Finnish textbook structure and printed references

Status: done

## Story

As a parent,
I want recognised page numbers, headings, exercises and diagrams alongside the source,
So that I can check the material against the physical book.

## Acceptance Criteria

**Given** equivalent photographs and PDF input with printed page 42 at PDF position 5
**When** recognition runs
**Then** the review shows printed page 42 separately from physical position 5 and retains the original locator
**And** the extracted chapter, section, exercise, Finnish instructions, symbols, tables and diagrams correspond to the reviewed page key.

**Given** a frozen set of 20 distinct legible pages in both formats
**When** a reviewer compares the first extraction for each format against the key
**Then** at least 19 of 20 pages pass independently for photographs and PDFs, counting uncertain, missing and failed results as failures
**And** each passing page matches printed reference, instruction meaning, mathematics and required visual relationships. Save first-pass scores separately from corrections.

**Given** external recognition or indexing is needed
**When** the provider adapter prepares a request
**Then** each task requires its own current permission and sends only the selected source material needed for that task
**And** an unavailable or unapproved provider leaves the original intact with an actionable status and zero unauthorised dispatches.

_References — FR07, FR10 · NFR10, NFR15, NFR17, NFR23 · DR05–06, DR14 · TS01 · UX-DR29, 68, 211 · DM02–03_

## Tasks / Subtasks

- [x] Extract Finnish headings, printed references, exercises and visual cues. Invoke an approved vision provider once per necessary page after rechecking provider and child consent. Retain the first extraction separately.
- [x] Test Finnish characters, image-only inputs, uncertain extraction, minimal dispatch, disabled processing and traceability.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Pilot checks (open)

- [ ] No live provider was called. Freeze 20 distinct reviewed page keys, import each as a photo and PDF, and compare the first extraction for printed number, instructions, mathematics and visual relationships. Count uncertainty, missing results and failures as failures. Keep both score sheets separate from later corrections. Each format needs at least 19 passes.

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

Parsed Finnish text, headings, printed references, exercise cues and simple vector partitions or grids. An approved vision model may transcribe a photograph or scan. A missing grant leaves the original open for manual correction.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/ingestion/__init__.py`
- `deeptutor/school_learning/ingestion/documents.py`
- `deeptutor/school_learning/ingestion/recognition.py`
- `deeptutor/school_learning/jobs/imports.py`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/PageEditor.tsx`
- `web/features/school-learning/textbooks/BookReview.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`
- `tests/school_learning/test_book_recognition.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Checked consent per dispatch, image normalization, no provider fallback and preservation of the initial extraction through corrections. The model cannot approve source skills. The parser cannot infer arbitrary diagram semantics.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
