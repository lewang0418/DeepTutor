# Story 2.5: Follow an import through interruption and retry

Status: done

## Story

As a parent,
I want to see which pages are processing and recover interrupted work,
So that I can finish an import without starting over.

## Acceptance Criteria

**Given** the server has accepted a photo or PDF processing job
**When** Alex views its progress
**Then** the first visible status meets the WA20 p95 limit of two seconds under the PRD benchmark procedure
**And** page states update through completion, review or failure without a manual refresh. Processing completion never implies parent verification.

**Given** the browser disconnects or a worker stops during processing
**When** Alex reconnects and an expired job lease is reclaimed
**Then** the latest confirmed page states return and stale workers cannot overwrite them
**And** retrying failed items leaves successful items intact with no duplicate pages.

**Given** a transient service failure, cancellation or permission change
**When** the job coordinator evaluates another attempt
**Then** transient failures stop after three total attempts, and cancellation or lost authority blocks further dispatch
**And** uncertain external effects require reconciliation before a retry. The parent sees a safe recovery action when still authorised.

_References — FR07–09 · NFR06, NFR21–23, NFR28 · WA20, WA26, WA28 · UX-DR28, 181, 211, 214–215 · architecture AV13_

## Tasks / Subtasks

- [x] Claim imports with lease tokens, limited retries and ownership checks. Expose status, retry and cancellation. Reconcile stale workers on pending status requests.
- [x] Verify interrupted leases, three transient attempts, permanent errors, cancellation, lost authority and stale completions.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Pilot checks (open)

- [x] [Isolated desktop workload](school-workload-verification.md) with one active user and with two learners and a parent.
- [ ] WA20 on the pilot devices remains open. Record job acceptance to first visible status for 20 runs on each prescribed device and load, then verify the p95 limit of two seconds.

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

The status API acknowledges a durable queued job. The review view polls active jobs and resumes on reconnect. A maintenance entry point can reclaim expired leases.

### File List

- `deeptutor/api/routers/school_learning/textbooks.py`
- `deeptutor/school_learning/application/textbook_service.py`
- `deeptutor/school_learning/contracts/textbooks.py`
- `deeptutor/school_learning/storage/textbooks.py`
- `deeptutor/school_learning/jobs/__init__.py`
- `deeptutor/school_learning/jobs/imports.py`
- `deeptutor/school_learning/storage/imports.py`
- `deeptutor/school_learning/textbooks.py`
- `web/app/(workspace)/school/parent/textbooks/page.tsx`
- `web/features/school-learning/textbooks/TextbookImporter.tsx`
- `web/features/school-learning/textbooks/BookReview.tsx`
- `web/features/school-learning/textbooks/messages.ts`
- `tests/school_learning/test_textbooks.py`
- `tests/school_learning/integration/test_textbook_routes.py`
- `web/tests/school-learning-textbooks.spec.tsx`
- `web/tests/e2e/school-textbooks.audit.ts`

## Senior Developer Review

Self-review completed on 2026-12-26. Simulated expiry, late completion, revocation, cancellation, three failed attempts, lost responses and unknown dispatch effects. An uncertain provider result requires a local-only reconciliation. Expired staging files from interrupted workers have a scoped cleanup path.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed the authorised import, retry, correction and retention paths. The original extraction now survives a retake. Automated integration and isolated restore checks passed.

[Integration results](school-verification.md#epic-2) · [Open pilot checks](school-pilot-checks.md)
