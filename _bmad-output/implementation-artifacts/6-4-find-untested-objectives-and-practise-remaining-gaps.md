# Story 6.4: Find untested objectives and practise remaining gaps

Status: done

## Story

As a learner,
I want to see which assigned skills still need work,
So that I can choose the next permitted practice activity.

## Acceptance Criteria

**Given** three assigned objectives with two assessed and one untouched
**When** Emma opens progress
**Then** coverage shows two of three and names the untested objective
**And** the assignment cannot meet its mastery target until every assigned objective reaches it.

**Given** one assisted attempt and no delayed check
**When** Emma reviews the skill
**Then** independent application needs more evidence and retention is untested
**And** the screen distinguishes task completion, evidenced level and configured target.

**Given** a below-target objective or a new error after past success
**When** Emma starts recommended practice
**Then** the next item targets the remaining need within the current scope
**And** a withdrawn objective is excluded and no prior achievement is silently revoked.

_References — FR34–35, FR38 · ML7 · BR08 · DR27 · UX-DR44–45, 65, 121, 143, 216_

## Tasks / Subtasks

- [x] Use three objectives, a scope change and a hard stop. Compare coverage and task completion against the target.
- [x] Resolve the active verified scope and each objective. Calculate assessed count, name untested objectives and select the missing practice under server time limits.
- [x] Link a practice action to the authorised assignment and objective. Display the goal separately from the demonstrated result.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Use assigned_scopes, balance and StartLesson from Epics 3 and 4. The client cannot pick an easier assessment kind. See [Story 6.3](6-3-demonstrate-application-on-familiar-and-unfamiliar-problems.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/mastery/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-64-find-untested-objectives-and-practise-remaining-gaps) and [acceptance rules](../planning-artifacts/prd.md#knowledge-mastery-and-retention)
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

Active assignment scopes supply the objectives and current target. Coverage, completion and target satisfaction have separate values. The practice action passes only the assignment, objective and mode to the lesson service.

Signed synthetic households used the family router, isolated storage and guardian links. The assignment, clock and lesson fixtures exercised the shared interfaces. The lesson hooks, Today links, route index, translations, cleanup and contracts were connected during integration. Educational review and observed family results are open release checks.

### File List

- `_bmad-output/implementation-artifacts/6-4-find-untested-objectives-and-practise-remaining-gaps.md`
- `deeptutor/api/routers/school_learning/mastery.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/contracts/mastery.py`
- `deeptutor/school_learning/domain/evidence.py`
- `deeptutor/school_learning/domain/mastery.py`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_outcome_routes.py`
- `tests/school_learning/outcomes/test_progress.py`
- `tests/school_learning/outcomes/test_rubric.py`
- `web/app/(workspace)/school/practice/page.tsx`
- `web/features/school-learning/mastery/MasteryIndicator.tsx`
- `web/features/school-learning/mastery/Practice.tsx`
- `web/features/school-learning/mastery/messages.ts`
- `web/features/school-learning/mastery/usePrivateReport.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-mastery.audit.ts`
- `web/tests/school-mastery.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

A late miss on a difficult problem could recommend work above a missing prerequisite. The server now prioritises that prerequisite. Confirmed that target completion requires every objective, excluded objectives cannot be practised and a correction opens a fresh opportunity.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 6.4 for the Grade 4 pilot.

### Integration review · 2026-12-27

Independent integration review covered current and revoked authority, evidence thresholds, recovery and browser behaviour. The controlled time checks use synthetic data. Educational and device checks remain open.

[Integration results](school-verification.md#epic-6) · [Open pilot checks](school-pilot-checks.md)
