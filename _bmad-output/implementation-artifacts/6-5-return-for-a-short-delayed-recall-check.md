# Story 6.5: Return for a short delayed recall check

Status: done

## Story

As a learner,
I want a fresh review in Today when it is due,
So that I can see what I remember after a break.

## Acceptance Criteria

**Given** a synthetic eligible objective, a controlled clock and a configured two- or three-day pilot delay
**When** the clock crosses its due time
**Then** Today offers one fresh problem on that objective with no automatic mathematical help
**And** before it is due the review is absent and a caught-up state is distinct from a failed load.

**Given** Emma independently solves and explains the fresh problem
**When** the review is confirmed
**Then** record actual elapsed time and the early recall outcome once
**And** a missed check stays untested and an unsuccessful response returns the objective to practice.

**Given** an expired allowance, revoked source or duplicate scheduler run
**When** the queue refreshes
**Then** there is no duplicate or unauthorised activity and a time-blocked review waits for a permitted session
**And** the early check cannot substitute for the Level 5 seven-day check. Record SC06 separately in the [family pilot](../planning-artifacts/prd.md#pilot-verification-checklist).

_References — FR37–38 · ML5 · SC06 · NFR21–24 · UX-DR9, 44, 78, 93, 101, 209, 216_

## Tasks / Subtasks

- [x] Cross the two- and three-day boundaries on a controlled clock, repeat a scheduler run and block an expired allowance.
- [x] Schedule a fresh independent check from actual practice with the existing practice scheduler. Keep elapsed time and early recall separate from long-term mastery.
- [x] Show due work on Today with distinct caught-up, waiting and retry states.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Reserve the family SC06 result for real participation. The lesson service owns new problem selection, concurrency and session resumption. See [Story 6.4](6-4-find-untested-objectives-and-practise-remaining-gaps.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/mastery/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-65-return-for-a-short-delayed-recall-check) and [acceptance rules](../planning-artifacts/prd.md#knowledge-mastery-and-retention)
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

Today derives due checks from retained evidence with the existing Practice scheduler. A two- or three-day interval begins with successful practice. A failed check leads to practice and a new chance. No background job or duplicate queue entry is required.

Signed synthetic households used the family router, isolated storage and guardian links. The assignment, clock and lesson fixtures exercised the shared interfaces. The lesson hooks, Today links, route index, translations, cleanup and contracts were connected during integration. Educational review and observed family results are open release checks.

### File List

- `_bmad-output/implementation-artifacts/6-5-return-for-a-short-delayed-recall-check.md`
- `deeptutor/api/routers/school_learning/mastery.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/contracts/mastery.py`
- `deeptutor/school_learning/domain/evidence.py`
- `deeptutor/school_learning/domain/mastery.py`
- `deeptutor/school_learning/integrations/practice.py`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_outcome_routes.py`
- `tests/school_learning/outcomes/test_progress.py`
- `tests/school_learning/outcomes/test_rubric.py`
- `web/features/school-learning/mastery/DueReviews.tsx`
- `web/features/school-learning/mastery/MasteryIndicator.tsx`
- `web/features/school-learning/mastery/messages.ts`
- `web/features/school-learning/mastery/usePrivateReport.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-mastery.audit.ts`
- `web/tests/school-mastery.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Tested before and at both due boundaries, with the upstream debug shortcut enabled. A blocked review shows a waiting message, withdrawn scopes disappear, and a load failure cannot say the learner is caught up. SC06 still requires an observed family session.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 6.5 for the Grade 4 pilot.

### Integration review · 2026-12-27

Independent integration review covered current and revoked authority, evidence thresholds, recovery and browser behaviour. The controlled time checks use synthetic data. Educational and device checks remain open.

[Integration results](school-verification.md#epic-6) · [Open pilot checks](school-pilot-checks.md)
