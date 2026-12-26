# Story 7.1: See each authorised child’s progress together

Status: done

## Story

As a linked parent,
I want a family overview organised by child,
So that I can see who needs attention without opening every answer.

## Acceptance Criteria

**Given** two linked learners and one unrelated account
**When** Alex opens Overview with view_reports for both children
**Then** each linked child has a separate card with assignment progress, activity and assessed objectives
**And** the unrelated learner is absent from records, counts, filters and direct-ID responses.

**Given** a new child with no activity and a child whose results are unavailable
**When** the overview loads
**Then** no activity and load failure have distinct messages
**And** retrying one card does not replace the other child’s results.

**Given** the WA21 benchmark under individual and concurrent family workloads
**When** the parent opens the dashboard in 20 trials per workload
**Then** the 19th sorted time to visible results is at most three seconds in each workload
**And** all errors and timeouts are recorded and neither a spinner nor an empty shell counts as results.

_References — FR43 · NFR07–09, NFR14 · WA08, WA21 · UX-DR10, 33, 70, 127, 195_

## Tasks / Subtasks

- [x] Load two authorised children and one unrelated account. Simulate a single unavailable card and verify results and retry isolation.
- [x] Project each authorised child from current school permissions and active guardian links. Isolate card failure and distinguish it from no work.
- [x] Place progress-first cards in the parent workspace with activity and coverage.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

- [x] Measured painted reports in 20 single-user and 20 household trials on the integrated desktop build. [Verified in Epic 7](school-verification.md#epic-7).

## Dev Notes

Use the read-only pattern in deeptutor/multi_user/guardian_reading.py. Do not copy the admin bypass in the ordinary guardian report route. Use the shared lesson contracts and existing authenticated workspace from Story 1.1. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/insights/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-71-see-each-authorised-childs-progress-together) and [acceptance rules](../planning-artifacts/prd.md#parent-dashboard-and-learning-continuity)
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

The workspace displays a separate card for each child with report permission. Each independent request returns progress, current activity and assessed objectives. Empty and unavailable states are different and retrying one card leaves the other mounted.

The shared parent workspace supplies the authorised roster. Integration registered the insights router and the school-insights language bundle. Each card retrieves only its own current report. No new database migration is needed. Signed household tests use temporary stores and controlled assignment fixtures. Browser fixtures validate behaviour independently of live latency.

The WA21 helper times navigation to painted results for all expected children. Use two distinct signed learner sessions and a parent for the concurrent workload. Supply a prior assessed objective for each child and all reportable usernames. Record every error or timeout and compare the 19th sorted result over 20 trials separately in each workload. The synthetic measurements are recorded in the integration report. Device and family checks remain open.

### File List

- `tests/school_learning/integration/test_family_insights.py`
- `_bmad-output/implementation-artifacts/7-1-see-each-authorised-childs-progress-together.md`
- `deeptutor/api/routers/school_learning/insights.py`
- `deeptutor/school_learning/application/insights.py`
- `deeptutor/school_learning/contracts/insights.py`
- `tests/school_learning/outcomes/test_insights.py`
- `web/features/school-learning/insights/FamilyOverview.tsx`
- `web/features/school-learning/insights/Report.tsx`
- `web/features/school-learning/insights/messages.ts`
- `web/features/school-learning/mastery/usePrivateReport.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/fixtures/school-wa21.ts`
- `web/tests/e2e/school-insights.audit.ts`
- `web/tests/fixtures/school-report.ts`
- `web/tests/school-insights.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Verified signed household roles, a denied direct ID, a single unavailable report, and current permissions. The timing instrument rejects unsuccessful cards and waits for confirmed visible results. A superseded React development GET is accepted only when its identical replacement finishes in the same trial.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 7.1 for the Grade 4 pilot.

### Integration review · 2026-12-27

A separate reviewer traced the progress calculations, textbook revisions, permissions, refresh ordering and 168-hour boundary. Corrected ungraded coverage, mixed difficulty, an unrelated loaf-size response, opt-out erasure and stale source links. Regression tests cover each case. The signed household trial used synthetic data. See [the timings](school-workload-verification.md) for all single and concurrent trials.

[Integration results](school-verification.md#epic-7) · [Open pilot checks](school-pilot-checks.md)
