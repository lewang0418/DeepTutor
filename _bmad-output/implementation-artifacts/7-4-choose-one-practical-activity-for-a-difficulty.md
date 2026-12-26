# Story 7.4: Choose one practical activity for a difficulty

Status: done

## Story

As a parent,
I want a short recommendation tied to the observed mistake,
So that I can help with an activity I understand.

## Acceptance Criteria

**Given** an active unit-fraction observation
**When** Alex opens the recommendation
**Then** one suggested activity asks him to fold two equal strips into thirds and quarters and invite Emma to explain which piece is larger
**And** the card identifies the supporting objective and permits practising together, editing the assignment if authorised or continuing observation.

**Given** no active pattern or a cleared flag
**When** the recommendations refresh
**Then** a stale intervention disappears and ordinary practice can continue
**And** no unsupported diagnosis, out-of-scope material or silent assignment change is introduced.

**Given** a known recurring difficulty on a desktop or tablet
**When** an observer times the parent from opening Overview to naming the difficulty and one matching action
**Then** the correct pair is identified in under 60 seconds per tested child
**And** record the result separately from page-load latency and keep family comparison notes outside the application.

_References — FR44–45 · BR06 · SC08 · NFR27 · UX-DR10, 34, 71–72, 79, 103, 115, 127, 136, 261_

## Tasks / Subtasks

- [x] Show the matching activity for an active flag and verify absence after clearance. Exercise edit permissions.
- [x] Link the unit-fraction observation to one practical action for the assigned objective.
- [x] Provide equal-strip folding instructions, permission-aware assignment editing and the option to keep observing.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Never silently modify an assignment. The family’s timed identification of the action is a human observation, separate from application latency. See [Story 7.3](7-3-identify-a-recurring-misconception-without-labelling-the-child.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/insights/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-74-choose-one-practical-activity-for-a-difficulty) and [acceptance rules](../planning-artifacts/prd.md#parent-dashboard-and-learning-continuity)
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

An active observation offers one activity using equal strips divided into thirds and quarters. The learner’s objective, relevant response times and an optional later correction accompany the activity. Parents can practise together, open an authorised assignment edit or return to observation.

The shared parent workspace supplies the authorised roster. Integration registered the insights router and the school-insights language bundle. Each card retrieves only its own current report. No new database migration is needed. Signed household tests use temporary stores and controlled assignment fixtures. Browser fixtures validate behaviour independently of live latency.

### File List

- `tests/school_learning/integration/test_family_insights.py`
- `_bmad-output/implementation-artifacts/7-4-choose-one-practical-activity-for-a-difficulty.md`
- `deeptutor/api/routers/school_learning/insights.py`
- `deeptutor/school_learning/application/insights.py`
- `deeptutor/school_learning/contracts/insights.py`
- `deeptutor/school_learning/domain/misconception.py`
- `tests/school_learning/outcomes/test_insights.py`
- `tests/school_learning/outcomes/test_misconception.py`
- `web/app/(workspace)/school/parent/recommendations/page.tsx`
- `web/features/school-learning/insights/FamilyOverview.tsx`
- `web/features/school-learning/insights/Recommendations.tsx`
- `web/features/school-learning/insights/Report.tsx`
- `web/features/school-learning/insights/messages.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-insights.audit.ts`
- `web/tests/fixtures/school-report.ts`
- `web/tests/school-insights.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Confirmed the report-only path has no material controls, expired recommendations disappear on refresh, and navigation to a specific activity focuses it only after the current report loads. No choice changes the assignment automatically. The under-60-second family identification check remains a separate human observation outside the application.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 7.4 for the Grade 4 pilot.

### Integration review · 2026-12-27

A separate reviewer traced the progress calculations, textbook revisions, permissions, refresh ordering and 168-hour boundary. Corrected ungraded coverage, mixed difficulty, an unrelated loaf-size response, opt-out erasure and stale source links. Regression tests cover each case. The signed household trial used synthetic data. See [the timings](school-workload-verification.md) for all single and concurrent trials.

[Integration results](school-verification.md#epic-7) · [Open pilot checks](school-pilot-checks.md)
