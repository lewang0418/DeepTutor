# Story 6.7: Review progress without mistaking activity for mastery

Status: done

## Story

As a learner,
I want a clear progress view for each objective,
So that I can explain what improved and what to try next.

## Acceptance Criteria

**Given** a mix of untested, assisted, achieved and review-due objectives
**When** Emma opens the five-level indicator
**Then** it labels demonstrated level, goal, latest result and missing evidence separately
**And** text and accessible labels distinguish the states without relying on colour, XP or completed exercise count.

**Given** Emma later misses a comparable question
**When** she reopens the objective
**Then** the earlier demonstrated level remains alongside the recent difficulty
**And** a scoped next practice action appears without a punitive message.

**Given** a parent deletes or expires supporting data
**When** the view and personalisation inputs refresh
**Then** removed evidence is no longer retrievable or reused and dependent displays are reconciled
**And** no stale value appears on another device or another child’s profile.

_References — FR34–38 · NFR13, NFR20, NFR25–26 · UX-DR45–46, 65, 110, 121, 132, 143, 216, 240_

## Tasks / Subtasks

- [x] Check mixed histories and a later error. Verify removal, expiry, role changes and an unavailable response.
- [x] Rebuild progress only from permitted current facts, including after deletion or retention changes.
- [x] Show a Finnish five-level indicator with goal, latest result, missing evidence and a permitted next action using text and accessible labels.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Build on the evidence replay and scoped review policy from Stories 6.1–6.6. Discard stale private responses on navigation or revocation. See [Story 6.6](6-6-demonstrate-deep-mastery-after-seven-days.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/mastery/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-67-review-progress-without-mistaking-activity-for-mastery) and [acceptance rules](../planning-artifacts/prd.md#knowledge-mastery-and-retention)
- [Architecture decisions AV02–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace journeys](../planning-artifacts/ux-design-specification.md#user-journey-flows) and [project rules](../project-context.md)
- [SQLite conflict handling](https://sqlite.org/lang_upsert.html), [React effect cleanup](https://react.dev/reference/react/useEffect), [Next search parameters](https://nextjs.org/docs/app/api-reference/functions/use-search-params)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- `uv run --no-sync python -m pytest -q tests/school_learning/outcomes deeptutor/learning/tests/{test_scheduler,test_mastery_state_integrity}.py` passed 90 tests, including 33 focused outcome tests.
- Scoped Ruff and mypy passed. Web ESLint, TypeScript, dependency checks and eight Vitest tests passed against locally generated contracts.
- `school-mastery.audit.ts` passed five Chromium cases with fixture APIs, including both layouts and themes, 390/820/1440px widths, 100% and 200% root text, keyboard operation and 44px controls.

### Completion Notes List

The Finnish indicator exposes the demonstrated level, target, recent answer and evidence still needed. Details keep all eight dimensions inspectable. A new review checks current scope, retention and permissions each time. The browser cancels obsolete loads and clears private data on account changes or page restoration.

Signed synthetic households used the family router, isolated storage and guardian links. The assignment, clock and lesson fixtures exercised the shared interfaces. The lesson hooks, Today links, route index, translations, cleanup and contracts were connected during integration. Educational review and observed family results are open release checks.

### File List

- `_bmad-output/implementation-artifacts/6-7-review-progress-without-mistaking-activity-for-mastery.md`
- `deeptutor/api/routers/school_learning/mastery.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/contracts/mastery.py`
- `deeptutor/school_learning/domain/evidence.py`
- `deeptutor/school_learning/domain/mastery.py`
- `deeptutor/school_learning/mastery.py`
- `deeptutor/school_learning/storage/evidence.py`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_outcome_routes.py`
- `tests/school_learning/outcomes/test_progress.py`
- `tests/school_learning/outcomes/test_rubric.py`
- `web/app/(workspace)/school/practice/page.tsx`
- `web/features/school-learning/mastery/DueReviews.tsx`
- `web/features/school-learning/mastery/MasteryIndicator.tsx`
- `web/features/school-learning/mastery/Practice.tsx`
- `web/features/school-learning/mastery/messages.ts`
- `web/features/school-learning/mastery/usePrivateReport.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-mastery.audit.ts`
- `web/tests/school-mastery.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Corrected text overflow caught by the 390px browser check at 200% text. Verified keyboard disclosure, current assignment filtering and removal of expired or disabled history. A cleared supporting attempt can no longer block a lesson correction or resurrect evidence.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 6.7 for the Grade 4 pilot.

### Integration review · 2026-12-27

Independent integration review covered current and revoked authority, evidence thresholds, recovery and browser behaviour. The controlled time checks use synthetic data. Educational and device checks remain open.

[Integration results](school-verification.md#epic-6) · [Open pilot checks](school-pilot-checks.md)
