# Story 6.6: Demonstrate deep mastery after seven days

Status: done

## Story

As a learner,
I want to explain a skill and apply it again after a delay,
So that my highest level reflects lasting understanding.

## Acceptance Criteria

**Given** Level 4 on a recorded date
**When** Emma completes an independent teach-back and five fresh delayed problems seven days after Level 4
**Then** at least four independent correct first responses plus the teach-back establish Level 5 Deep mastery
**And** three of five, an incomplete set or a missing teach-back leaves Level 4.

**Given** a seven-day check that was missed or completed late
**When** the history is displayed
**Then** a missed check remains untested and a later check shows its actual delay separately
**And** neither an early check nor a late result is counted in the day-seven metric.

**Given** a controlled history covering all levels
**When** the same rubric version is replayed twice
**Then** the highest demonstrated level and outstanding checks match the reviewed key on both runs
**And** ML1 accuracy, ML2 reasoning, ML3 transfer, ML4 independence, ML5 retention, ML6 consistency, ML7 coverage and ML8 correction remain separately inspectable.

_References — FR34–37 · ML1–6, ML8 · DR27 · NFR20, NFR22 · UX-DR9, 45, 78, 93, 121, 132_

## Tasks / Subtasks

- [x] Replay complete five-level histories and test just below each threshold, missing teach-back, early and late work, and incomplete sets.
- [x] Require a valid independent teach-back and four independent successes on a set of five fresh problems after seven days. Preserve separate day-seven and late observations.
- [x] Expose delayed review and teach-back actions only when eligible. Keep untested checks visible with actual delay after assessment.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Base the seven-day interval on the recorded Level 4 time. Keep all eight dimensions inspectable and avoid scoring the same attempt twice. See [Story 6.5](6-5-return-for-a-short-delayed-recall-check.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/mastery/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-66-demonstrate-deep-mastery-after-seven-days) and [acceptance rules](../planning-artifacts/prd.md#knowledge-mastery-and-retention)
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

From 168 elapsed hours after Level 4, a verified teach-back and four independent successes in one five-problem set establish Level 5. A late set retains its actual delay. The day-seven metric records the first full set completed between 168 and 192 elapsed hours, excluding the upper bound.

Signed synthetic households used the family router, isolated storage and guardian links. The assignment, clock and lesson fixtures exercised the shared interfaces. The lesson hooks, Today links, route index, translations, cleanup and contracts were connected during integration. Educational review and observed family results are open release checks.

### File List

- `_bmad-output/implementation-artifacts/6-6-demonstrate-deep-mastery-after-seven-days.md`
- `deeptutor/api/routers/school_learning/mastery.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/contracts/mastery.py`
- `deeptutor/school_learning/domain/evidence.py`
- `deeptutor/school_learning/domain/mastery.py`
- `deeptutor/school_learning/integrations/practice.py`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_outcome_routes.py`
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

Tested partial sets, three and four successes, absent and unsuccessful teach-back, translation and assisted answers, late checks and repeated replay. The report now distinguishes an unsuccessful teach-back from an untested one. Different delayed sets cannot be pooled.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 6.6 for the Grade 4 pilot.

### Integration review · 2026-12-27

Independent integration review covered current and revoked authority, evidence thresholds, recovery and browser behaviour. The controlled time checks use synthetic data. Educational and device checks remain open.

[Integration results](school-verification.md#epic-6) · [Open pilot checks](school-pilot-checks.md)
