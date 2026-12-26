# Story 3.4: Respect one daily allowance across devices

Status: done

## Story

As a learner,
I want the same remaining time when I change devices,
So that I can finish or continue according to my parent’s chosen rule.

## Acceptance Criteria

**Given** a controlled clock and a 15-minute allowance
**When** activity reaches 900 seconds
**Then** strict mode ends practice and offers only Finish, flexible mode offers Finish or voluntary continuation without an extra cap, and limited extension offers Finish or the authorised extra time
**And** a five-minute extension stops at 1,200 seconds, including after a reconnect. The server refuses additional practice once a hard limit is reached.

**Given** Emma is active on a tablet from 10:00 to 10:10 and a laptop from 10:05 to 10:12 on the same assignment
**When** the server reconciles the intervals
**Then** it records 12 minutes and shows three remaining from a 15-minute allowance
**And** refreshing, switching devices or repeating the same heartbeat neither resets nor doubles the total.

**Given** a stale device and an active interval crossing midnight in Europe/Helsinki
**When** the configured activity timeout expires or the local day changes
**Then** stale activity ends at the configured cutoff and the interval splits at local midnight
**And** tests cover both daylight-saving transitions, preserve another learner’s independent balance and verify that changing the browser clock cannot extend practice.

_References — FR17–18 · NFR24, NFR28 · SC12, TS06, DR26 · UX-DR47, 112, 119, 206 · DM15, architecture AV06_

## Tasks / Subtasks

- [x] Accumulate the union of live heartbeat intervals per assignment and learner using server time. Split at local midnight and gate continuation across devices.
- [x] Verify overlap, timeout, DST, strict limit, flexible opt-in and one capped extension.
- [x] Verify current permissions and protected data handling in both layouts. Run focused tests before integration.

## Follow-up verification

- [x] Signed exercise and help tests covered the last second of practice, Finish, resume and all three continuation policies. [Verified in Epic 5](school-verification.md#epic-5).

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

Active browser sessions send a heartbeat every 15 seconds and pause on hide, exit or 90 seconds of inactivity. The server applies a 45-second stale cutoff and counts overlapping devices once, per learner and assignment. Explicit continuation is required at the limit. Server-observed practice can start a pulse before the first browser heartbeat.

### File List

- `deeptutor/api/routers/school_learning/assignments.py`
- `deeptutor/school_learning/application/assignment_service.py`
- `deeptutor/school_learning/contracts/assignments.py`
- `deeptutor/school_learning/storage/assignments.py`
- `deeptutor/school_learning/domain/learning_time.py`
- `deeptutor/school_learning/storage/migrations/003_assignments.sql`
- `deeptutor/school_learning/assignments.py`
- `web/features/school-learning/assignments/useLearningTime.ts`
- `web/features/school-learning/assignments/AssignmentFacts.tsx`
- `web/features/school-learning/assignments/messages.ts`
- `tests/school_learning/assignment_fixtures.py`
- `tests/school_learning/integration/test_assignment_routes.py`
- `web/tests/school-learning-assignments.spec.tsx`
- `web/tests/e2e/school-assignments.audit.ts`
- `tests/school_learning/test_learning_time.py`

## Senior Developer Review

Self-review completed on 2026-12-26. Checked 720 elapsed seconds and 180 remaining for overlapping devices, repeated pulses, separate students and assignments, local midnight and both Helsinki clock changes. At 900 seconds all modes stop pending an allowed choice. A limited extension stops at 1,200 seconds and flexible continuation is uncapped. No client timestamp is accepted.


## Change Log

- 2026-12-26 — Prepared, implemented and tested the story. Submitted for integration review.

### Integration review · 2026-12-26

Reviewed server authority, exact source selection, account changes, time limits and restore behaviour. Isolated integration and regression checks passed. Follow-on features retain their own acceptance checks.

[Integration results](school-verification.md#epic-3) · [Open pilot checks](school-pilot-checks.md)
