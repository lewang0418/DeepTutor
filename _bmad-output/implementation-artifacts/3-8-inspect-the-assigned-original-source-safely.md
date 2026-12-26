# Story 3.8: Inspect the assigned original source safely

Status: done

## Story

As a learner,
I want to see the original textbook material behind my assignment,
So that I can check the source without losing my place.

## Acceptance Criteria

**Given** printed page 42 is at PDF position 5 and a second verified book uses photographs
**When** Emma opens the source for each assigned reference
**Then** every reviewed case opens the correct original revision, printed number and permitted region with the mathematical notation and visual relationships intact
**And** unrelated pages, sections, thumbnails and raw file downloads are inaccessible even by direct URL.

**Given** narrow and wide layouts
**When** Emma opens and closes the source by touch or keyboard
**Then** a narrow layout provides a returnable full-width view and a wider layout supports side-by-side inspection
**And** returning restores the originating control, current location and any draft supplied by the host. A synthetic host verifies draft preservation before the exercise UI is available.

**Given** the original is unavailable or access has been revoked
**When** the source is reopened
**Then** the viewer explains the permitted recovery action without exposing protected content
**And** it never substitutes a nearby page or an unrestricted document.

_References — FR19–20 · NFR17–18, NFR25–26 · DR14 · UX-DR38, 107, 197, 203, 229–230, 242–243, 248_

## Tasks / Subtasks

- [x] Serve only the selected source image and its verified text from the current revision. Preserve a host draft and restore focus after the inline viewer closes.
- [x] Check wrong files, missing assets and revoked sources. Exercise narrow and wide layouts by keyboard.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Remaining acceptance checks

- [ ] Confirm notation and diagram fidelity on independently reviewed pilot originals and a physical touch device.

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

The source route returns a private, re-encoded PNG for the exact authorised revision. Excluded regions are blanked before cropping. The inline viewer keeps the host mounted, returns focus on close and clears protected data on changes to visibility or access.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/application/scoped_sources.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `web/app/(workspace)/school/assignments/page.tsx`
- `web/features/school-learning/assignments/TodayAssignments.tsx`
- `web/features/school-learning/assignments/SourceViewer.tsx`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`

## Senior Developer Review

Self-review completed on 2026-12-26. Compared pixel data against the correct original for printed page 42 at PDF position 5. Tested a photographic section with a contrasting excluded region, direct URL restrictions, draft preservation, keyboard return, narrow and wide layouts and revocation.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
