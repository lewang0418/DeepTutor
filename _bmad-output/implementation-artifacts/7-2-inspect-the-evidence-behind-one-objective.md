# Story 7.2: Inspect the evidence behind one objective

Status: done

## Story

As a parent with report permission,
I want to open a child’s objective and see the evidence,
So that I can distinguish time spent from demonstrated understanding.

## Acceptance Criteria

**Given** a completed assignment with mixed independent and assisted work
**When** Alex opens its details
**Then** he can see completion, mastery target, demonstrated level, recent activity and permitted assistance evidence separately
**And** the matching original source opens only if his current permissions allow it.

**Given** only one assisted success and no delayed check
**When** Alex inspects the objective
**Then** the view reports insufficient independent evidence and untested retention
**And** it shows neither a mastery claim nor a recurring difficulty.

**Given** access to one child is revoked while a report is open
**When** Alex navigates back, refreshes or resumes
**Then** the protected detail disappears and subsequent requests are denied
**And** other authorised reports still work and deleted observations cannot reappear.

_References — FR43 · BR08 · NFR08–10, NFR13, NFR20 · UX-DR33, 45, 70, 125, 127, 216_

## Tasks / Subtasks

- [x] Open objective details with mixed assistance, a missing delayed result and revoked report or source permissions.
- [x] Reuse the learner rubric on current scoped records, keeping completion, evidence and target separate. Resolve source links under material access.
- [x] Allow parents to expand individual objectives, see assistance and follow permitted source references.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Reuse the Story 6.7 indicator and report only the selected child’s retained history. See [Story 7.1](7-1-see-each-authorised-childs-progress-together.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/insights/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-72-inspect-the-evidence-behind-one-objective) and [acceptance rules](../planning-artifacts/prd.md#parent-dashboard-and-learning-continuity)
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

Opening the evidence shows completion, target, demonstrated level, recent activity and permitted assistance. Material permission independently controls the verified page link. Requests check active school authority and the guardian relationship on delivery.

The shared parent workspace supplies the authorised roster. Integration registered the insights router and the school-insights language bundle. Each card retrieves only its own current report. No new database migration is needed. Signed household tests use temporary stores and controlled assignment fixtures. Browser fixtures validate behaviour independently of live latency.

### File List

- `tests/school_learning/integration/test_family_insights.py`
- `_bmad-output/implementation-artifacts/7-2-inspect-the-evidence-behind-one-objective.md`
- `deeptutor/api/routers/school_learning/insights.py`
- `deeptutor/school_learning/application/insights.py`
- `deeptutor/school_learning/contracts/insights.py`
- `deeptutor/school_learning/domain/mastery.py`
- `tests/school_learning/outcomes/test_insights.py`
- `tests/school_learning/outcomes/test_rubric.py`
- `web/features/school-learning/insights/FamilyOverview.tsx`
- `web/features/school-learning/insights/Report.tsx`
- `web/features/school-learning/insights/messages.ts`
- `web/features/school-learning/mastery/MasteryIndicator.tsx`
- `web/features/school-learning/mastery/usePrivateReport.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-insights.audit.ts`
- `web/tests/fixtures/school-report.ts`
- `web/tests/school-insights.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

A single assisted answer leaves independent mastery and delayed recall untested. Fixed an ambiguity in which an unresolved answer supplied the last problem in a four- or five-item assessment. It remains visible without changing graded accuracy or advancing a level. The report clears on revocation, navigation and account changes.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 7.2 for the Grade 4 pilot.

### Integration review · 2026-12-27

A separate reviewer traced the progress calculations, textbook revisions, permissions, refresh ordering and 168-hour boundary. Corrected ungraded coverage, mixed difficulty, an unrelated loaf-size response, opt-out erasure and stale source links. Regression tests cover each case. The signed household trial used synthetic data. See [the timings](school-workload-verification.md) for all single and concurrent trials.

[Integration results](school-verification.md#epic-7) · [Open pilot checks](school-pilot-checks.md)
