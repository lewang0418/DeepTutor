# Story 7.3: Identify a recurring misconception without labelling the child

Status: done

## Story

As a parent,
I want to distinguish a recurring reasoning error from a one-off mistake,
So that I can intervene only when there is sufficient evidence.

## Acceptance Criteria

**Given** Emma independently explains on days 1, 3 and 6 that a larger denominator means a larger unit fraction on three distinct first responses for one objective
**When** the third qualifying response arrives
**Then** one active observation describes that reasoning on day 6
**And** the first and second responses alone generate no flag or diagnostic label.

**Given** duplicate submissions, corrections, assisted errors, missing reasoning, different misconceptions or other children’s attempts
**When** the evaluator counts the preceding 168 hours
**Then** none of those events supplies a missing qualifying response
**And** a translation-only attempt remains independent and distinct learner and objective histories never combine.

**Given** a later independent correction and an active observation
**When** Alex reviews it before and after the oldest qualifying response leaves the rolling window
**Then** the correction is visible alongside the observation while active and the flag clears once fewer than three remain
**And** disabled, expired or deleted history is excluded immediately and in-session assistance remains available.

_References — FR44 · FR29 integration · BR08 · DR23 · NFR13, NFR20, NFR22 · UX-DR71, 115, 117, 136_

## Tasks / Subtasks

- [x] At days 1, 3 and 6 test matching errors, assistance, duplicates, corrections, another learner, expiry and the 168-hour boundary.
- [x] Count distinct independent first responses with reviewed matching reasoning in a rolling window. Keep a later independent correction visible while the flag remains active.
- [x] Describe only the observed reasoning and clear stale flags on refresh.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Use the recorded misconception from Story 5.2 and independence from Story 6.1. A chosen fraction alone provides no explanation. See [Story 7.2](7-2-inspect-the-evidence-behind-one-objective.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/insights/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-73-identify-a-recurring-misconception-without-labelling-the-child) and [acceptance rules](../planning-artifacts/prd.md#parent-dashboard-and-learning-continuity)
- [Architecture decisions AV02–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace journeys](../planning-artifacts/ux-design-specification.md#user-journey-flows) and [project rules](../project-context.md)
- [SQLite conflict handling](https://sqlite.org/lang_upsert.html), [React effect cleanup](https://react.dev/reference/react/useEffect), [Next search parameters](https://nextjs.org/docs/app/api-reference/functions/use-search-params)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- `uv run --no-sync python -m pytest -q tests/school_learning/outcomes deeptutor/learning/tests/{test_scheduler,test_mastery_state_integrity}.py` passed 115 tests, with 58 focused school outcome checks.
- Scoped Ruff and mypy passed. Web ESLint, TypeScript, dependency checks and 14 Vitest tests passed against locally generated contracts.
- Nine focused Chromium scenarios passed in `school-mastery.audit.ts` and `school-insights.audit.ts` with synthetic API responses. These covered Classic and Modern layouts, light and dark themes, keyboard operation and reflow at 390/820/1440px with 100% and 200% root text.

### Completion Notes List

The server checks independent initial answers on distinct problems for one child and one objective. Three verified larger-denominator explanations within the preceding 168 hours activate one observation. The report identifies later independent reasoning and recalculates the flag on each read.

The shared parent workspace supplies the authorised roster. Integration registered the insights router and the school-insights language bundle. Each card retrieves only its own current report. No new database migration is needed. Signed household tests use temporary stores and controlled assignment fixtures. Browser fixtures validate behaviour independently of live latency.

### File List

- `tests/school_learning/integration/test_family_insights.py`
- `_bmad-output/implementation-artifacts/7-3-identify-a-recurring-misconception-without-labelling-the-child.md`
- `deeptutor/api/routers/school_learning/insights.py`
- `deeptutor/school_learning/application/insights.py`
- `deeptutor/school_learning/contracts/insights.py`
- `deeptutor/school_learning/domain/misconception.py`
- `tests/school_learning/outcomes/test_insights.py`
- `tests/school_learning/outcomes/test_misconception.py`
- `web/features/school-learning/insights/FamilyOverview.tsx`
- `web/features/school-learning/insights/Report.tsx`
- `web/features/school-learning/insights/messages.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-insights.audit.ts`
- `web/tests/fixtures/school-report.ts`
- `web/tests/school-insights.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Confirmed the days 1, 3 and 6 case, the precise 168-hour boundary, duplicate problems, assistance, unclear reasoning, unrelated children, scope changes, opt-out and deletion. Deduplication precedes windowing so that repeating an older problem cannot fill the threshold.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 7.3 for the Grade 4 pilot.

### Integration review · 2026-12-27

A separate reviewer traced the progress calculations, textbook revisions, permissions, refresh ordering and 168-hour boundary. Corrected ungraded coverage, mixed difficulty, an unrelated loaf-size response, opt-out erasure and stale source links. Regression tests cover each case. The signed household trial used synthetic data. See [the timings](school-workload-verification.md) for all single and concurrent trials.

[Integration results](school-verification.md#epic-7) · [Open pilot checks](school-pilot-checks.md)
