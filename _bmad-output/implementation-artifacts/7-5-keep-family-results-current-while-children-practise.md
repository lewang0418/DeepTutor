# Story 7.5: Keep family results current while children practise

Status: done

## Story

As a linked parent,
I want an open dashboard to update safely,
So that I can review progress while both children are learning.

## Acceptance Criteria

**Given** two students submitting distinct results while a parent reviews progress
**When** the next successful automatic refresh completes
**Then** each result appears under the correct profile without manual reload
**And** there are no lost or duplicate submissions, wrong-child updates or cross-account disclosures.

**Given** out-of-order responses or an interrupted refresh
**When** the dashboard receives an older response after a newer one
**Then** it preserves the latest authorised results and indicates a pending refresh or error
**And** after account switch, logout or revocation all late responses for the old scope are discarded.

**Given** the approved single-user and family benchmarks
**When** the performance suite runs separately for each workload
**Then** all applicable NFR01–07 targets hold with the PRD trial procedure
**And** provider latency is reported separately and simulated failures never stand in for live timings.

_References — FR43–45 · NFR07–09, NFR14, NFR22, NFR28 · WA27, WA35 · UX-DR33, 70, 127, 262_

## Tasks / Subtasks

- [x] Exercise concurrent students, out-of-order loads, an interrupted refresh and a revoked relationship. Provide the dashboard timing helper for separate workloads.
- [x] Refresh only the active user’s authorised results, discarding older responses and invalidating protected detail after loss of access.
- [x] Make updates and retry status visible to the parent while preserving other working cards.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

- [x] Ran WA15–21 and checked concurrent refresh, replay and isolation in the integrated synthetic workload. Keep live provider and device approval open. [Verified in Epic 7](school-verification.md#epic-7).

## Dev Notes

Use the PRD 20-trial p95 procedure. Report synthetic and live measurements separately. A simulated provider cannot establish actual AI latency. See [Story 7.4](7-4-choose-one-practical-activity-for-a-difficulty.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/insights/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-75-keep-family-results-current-while-children-practise) and [acceptance rules](../planning-artifacts/prd.md#parent-dashboard-and-learning-continuity)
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

Each mounted child refreshes independently every five seconds. A new request aborts the older load. Recoverable interruptions mark only the previous summary as stale and hide actionable detail. Denial or an identity change discards the old report.

The shared parent workspace supplies the authorised roster. Integration registered the insights router and the school-insights language bundle. Each card retrieves only its own current report. No new database migration is needed. Signed household tests use temporary stores and controlled assignment fixtures. Browser fixtures validate behaviour independently of live latency.

The WA21 helper times navigation to painted results for all expected children. Use two distinct signed learner sessions and a parent for the concurrent workload. Supply a prior assessed objective for each child and all reportable usernames. Record every error or timeout and compare the 19th sorted result over 20 trials separately in each workload. The synthetic measurements are recorded in the integration report. Device and family checks remain open.

### File List

- `tests/school_learning/integration/test_family_insights.py`
- `_bmad-output/implementation-artifacts/7-5-keep-family-results-current-while-children-practise.md`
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

Two concurrent writers submitted eight distinct answers each and retried every answer while the signed parent read both reports. Each retained eight outcomes under the correct profile. Tested superseded responses, transient failures, a single revoked child and dashboard updates without manual reload. The two isolated workloads are recorded below. Device and authorised provider measurements remain open for the pilot.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 7.5 for the Grade 4 pilot.

### Integration review · 2026-12-27

A separate reviewer traced the progress calculations, textbook revisions, permissions, refresh ordering and 168-hour boundary. Corrected ungraded coverage, mixed difficulty, an unrelated loaf-size response, opt-out erasure and stale source links. Regression tests cover each case. The signed household trial used synthetic data. See [the timings](school-workload-verification.md) for all single and concurrent trials.

[Integration results](school-verification.md#epic-7) · [Open pilot checks](school-pilot-checks.md)
