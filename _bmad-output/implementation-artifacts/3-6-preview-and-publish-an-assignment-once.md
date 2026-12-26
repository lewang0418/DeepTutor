# Story 3.6: Preview and publish an assignment once

Status: done

## Story

As a linked parent,
I want to check the assignment before Emma receives it,
So that I can catch mistakes without restarting setup.

## Acceptance Criteria

**Given** a complete draft
**When** Alex previews Emma’s fractions assignment
**Then** the dedicated preview shows the learner, textbook, verified printed pages or sections, objective, Level 3 Apply target, Friday deadline, optional English, 15-minute allowance, chosen time mode and strict content boundary
**And** returning to edit preserves valid fields. Emma cannot access the draft.

**Given** two verified pilot pages and an authorised parent
**When** the observer times the path from beginning assignment creation through confirmed publication
**Then** elapsed time is less than 120 seconds
**And** one published assignment is retrievable by the intended learner. Record the two-page pilot separately from the eight-page example.

**Given** the publication acknowledgement is lost or the source changes after preview
**When** Alex resubmits the same unchanged request or tries to publish a stale preview
**Then** an authorised retry returns the original publication exactly once, while a stale unpublished draft requires fresh review
**And** server validation blocks invalid material, missing fields and revoked permissions without a partial publication.

_References — FR14–19 · NFR22, NFR27 · SC04, US09, WA25 · UX-DR6, 32, 69, 102, 177–178, 189, 204 · API12–13_

## Tasks / Subtasks

- [x] Show an explicit preview for the exact saved version. Publish atomically and allow safe replay of a lost acknowledgement.
- [x] Check current grants, stale sources, invalid fields, duplicate publication and a timed synthetic two-page path.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Remaining acceptance checks

- [ ] Observe a participating parent creating and publishing an assignment using two reviewed pilot pages. Record the actual elapsed time and verify it is under 120 seconds.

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

The editor saves privately, then requests a separate preview for the exact saved version. An authorised confirmation publishes that version atomically. Repeated acknowledgements return the same assignment. A superseded or expired review is unusable, and a change to English permission requires review before publication.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/domain/assignment_scope.py`
- `deeptutor/school_learning/assignments.py`
- `web/app/(workspace)/school/parent/assignments/page.tsx`
- `web/features/school-learning/assignments/AssignmentEditor.tsx`
- `web/features/school-learning/assignments/AssignmentFacts.tsx`
- `web/features/school-learning/assignments/ParentAssignments.tsx`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`
- `tests/school_learning/test_assignment_scope.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Checked retry after a lost response, stale page changes, permission changes and invalid payloads. A synthetic browser script timed creation through publication of pages 42–43 against the 120-second threshold. The separate eight-page fixture checks page-count behaviour.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
