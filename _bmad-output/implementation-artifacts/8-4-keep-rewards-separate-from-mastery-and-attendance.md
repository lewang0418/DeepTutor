# Story 8.4: Keep rewards separate from mastery and attendance

Status: done

## Story

As a learner,
I want to keep my achievements when I take a break,
So that I can return without a penalty.

## Acceptance Criteria

**Given** the same permitted evidence history with different test XP balances and badge sets
**When** the school rubric is replayed
**Then** the highest level, current evidence, outstanding checks and review schedule are identical
**And** editing the client display cannot write academic evidence or change server balances.

**Given** Emma finishes at a strict limit or misses a planned session
**When** she returns on a later day
**Then** her earned XP and badges are retained under the applicable data policy
**And** no streak penalty, competition, ranking or reward-recovery challenge appears.

**Given** a completed exercise that has no qualifying improvement
**When** the family compares completion, mastery and XP
**Then** the completion is recorded without manufacturing a reward or increasing the mastery level
**And** ordinary learning and voluntary return work even if the rewards view is unavailable.

_References — FR39–42 · DR24–26 · NFR20, NFR22, NFR24 · UX-DR80, 110, 119–121, 123_

## Tasks / Subtasks

- [x] Compare identical histories with altered awards. Test a break, expiry, shared-device switch and an ordinary completion.
- [x] Keep the academic rubric and review scheduler free of reward inputs. Preserve permitted achievements without attendance dependence.
- [x] Separate earned rewards from progress and make achievement load failure local to that view.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Apply current collection and retention policy. No rankings, streaks, competition or automatic pressure to practise. See [Story 8.3](8-3-celebrate-learning-without-interrupting-practice.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/rewards/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-84-keep-rewards-separate-from-mastery-and-attendance) and [acceptance rules](../planning-artifacts/prd.md#engagement-and-motivation)
- [Architecture decisions AV02–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace journeys](../planning-artifacts/ux-design-specification.md#user-journey-flows) and [project rules](../project-context.md)
- [SQLite conflict handling](https://sqlite.org/lang_upsert.html), [React effect cleanup](https://react.dev/reference/react/useEffect), [Next search parameters](https://nextjs.org/docs/app/api-reference/functions/use-search-params)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- `uv run --no-sync python -m pytest -q tests/school_learning/outcomes deeptutor/learning/tests/{test_scheduler,test_mastery_state_integrity}.py` passed 128 cases, including 71 school cases. Signed TestClient requests exercised a synthetic verified textbook, lesson responses, retries, parental matches, all five levels, both awards and delayed checks against the isolated school store.
- Scoped Ruff and mypy passed. Web ESLint, TypeScript, dependency checks and 20 targeted Vitest cases passed against locally generated contracts.
- Fourteen Chromium scenarios passed in `school-{mastery,insights,rewards}.audit.ts` with synthetic API responses. The five achievement scenarios covered keyboard navigation, 390/820/1440px reflow at 100% and 200% root text, reduced motion, changing learners, unavailable awards and a lesson through Finish with a strict limit on reopen.

### Completion Notes List

The signed read-only projection sums currently permitted improvements. The rubric, completion, time allowance and review schedule have no reward input. An unavailable achievement view leaves Today reachable. The summary can omit awards without disabling the lesson controls.

The integrated branch registers the router and Finnish and English messages, regenerates the API contracts and displays recognition and the award summary in the lesson. Signed requests, a production web build and an isolated upgrade exercised the complete path. The [pilot checklist](school-pilot-checks.md) keeps the physical tablet, screen reader and Finnish family observations open. No external model or real student data was used.

### File List

- `_bmad-output/implementation-artifacts/8-4-keep-rewards-separate-from-mastery-and-attendance.md`
- `deeptutor/api/routers/school_learning/rewards.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/application/rewards.py`
- `deeptutor/school_learning/contracts/rewards.py`
- `deeptutor/school_learning/domain/rewards.py`
- `deeptutor/school_learning/storage/migrations/008_rewards.sql`
- `deeptutor/school_learning/storage/rewards.py`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_end_to_end.py`
- `tests/school_learning/outcomes/test_rewards.py`
- `web/app/(workspace)/school/achievements/page.tsx`
- `web/features/school-learning/mastery/DueReviews.tsx`
- `web/features/school-learning/rewards/Achievements.tsx`
- `web/features/school-learning/rewards/Recognition.tsx`
- `web/features/school-learning/rewards/messages.ts`
- `web/tests/e2e/school-rewards.audit.ts`
- `web/tests/fixtures/school-achievements.ts`
- `web/tests/school-rewards.spec.tsx`
- `deeptutor/api/routers/school_learning/__init__.py`
- `deeptutor/school_learning/application/scoped_sources.py`
- `deeptutor/school_learning/mastery.py`
- `deeptutor/school_learning/recovery/policy.py`
- `deeptutor/school_learning/recovery/__init__.py`
- `tests/school_learning/integration/test_award_recovery.py`
- `tests/school_learning/outcomes/test_retention.py`
- `web/features/school-learning/locale.ts`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/tests/school-learning-exercise.spec.tsx`
- `tests/school_learning/integration/test_delayed_accuracy.py`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Compared identical evidence before and after removing test awards in an isolated database. The academic projection and schedule were identical. Tested a fourteen-day absence, strict time stop, expired evidence, parent cleanup, changed scope and a rejected client balance write. No attendance, ranking, streak or reward recovery mechanism was added.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 8.4 for the Grade 4 pilot.

### Integration review · 2026-12-27

Integration covered the signed lesson, award history and account changes, along with retry, concurrent delivery, expiry and recovery. A corrected response with maths help can supply the earlier assisted success. Only a distinct first independent response can qualify for XP. A labelled error puzzle earns a badge for valid reasoning and never adds XP. The isolated browser, migration and timing checks are recorded below. Device and family observations remain open.

[Integration results](school-verification.md#epic-8) · [Open pilot checks](school-pilot-checks.md)
