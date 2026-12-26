# Story 2.3: Capture and order several pages from a phone

Status: done

## Story

As a parent,
I want to review the sequence of photographs before submitting a batch,
So that the book retains the intended reading order.

## Acceptance Criteria

**Given** two photos captured in reverse order
**When** Alex reorders the thumbnails with labelled controls and submits from the phone
**Then** the server preserves the confirmed order and the parent can reopen both images
**And** the order can be changed without dragging or using a mouse.

**Given** a batch with a blurry middle image
**When** Alex replaces that image before submission and rotates the phone
**Then** the other images retain their positions and the current preview remains usable
**And** the rejected image is excluded from the submission.

**Given** a partial upload failure or a lost acknowledgement
**When** Alex retries the failed upload using the original batch and item identifiers
**Then** each accepted item appears once
**And** previously confirmed items keep their IDs and do not require recapture.

_References — FR08–09 · WA05, WA10–11 · UX-DR5, 28, 52–53, 56, 67, 214, 258_

## Tasks / Subtasks

- [x] Track immutable batch and item identifiers. Queue in visible order with move and replace controls. Preserve accepted server IDs on retry.
- [x] Check reverse captures, partial retry and same key with changed bytes. Verify recovery across a viewport change.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Pilot checks (open)

- [ ] Device camera behavior remains part of the household trial.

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

The preflight list supports labelled move, remove, retake and replacement actions. A confirmed sequence has stable batch and item identifiers. Successful files are skipped on retry.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/jobs/imports.py`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/TextbookImporter.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`

## Senior Developer Review

Self-review completed on 2026-12-26. Simulated a lost acknowledgement and retried the same item. A changed hash, owner, position or replacement revision conflicts. Rotation was exercised during the browser audit.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
