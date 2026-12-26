# Story 8.3: Celebrate learning without interrupting practice

Status: done

## Story

As a learner,
I want brief feedback that describes what improved,
So that I can feel proud and decide whether to continue.

## Acceptance Criteria

**Given** an assisted success followed by an independent one on the same skill
**When** the second result is confirmed
**Then** the message identifies that Emma solved this problem without a mathematical hint
**And** it compares only her own attempts and makes no wider mastery claim.

**Given** a verified correction or delayed recall
**When** the matching acknowledgement appears
**Then** it names the correction or actual recall delay and is brief, non-blocking and available as text
**And** reduced motion suppresses decorative movement and replay does not repeat the celebration.

**Given** a time limit or a learner choosing Finish
**When** the summary appears
**Then** the acknowledgement never obscures the permitted exit or adds practice time
**And** no countdown, lost-reward warning or pressure to continue appears.

_References — FR41 · BR01, BR07 · DR24–25 · UX-DR66, 80, 91, 120, 123, 126, 131–135, 144, 174, 207, 241_

## Tasks / Subtasks

- [x] Test fresh improvement, delayed recall, correction acknowledgements and replay, with Finish available.
- [x] Return recognition events only for newly confirmed qualifying changes. Keep actual elapsed time for successful recall.
- [x] Render short, non-blocking text beside feedback, with no animation requirement, countdown or prompt to extend time.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Use the lesson response and its stable replay identity. The permanent history must not replay transient celebrations. See [Story 8.2](8-2-see-why-a-badge-was-earned.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/rewards/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-83-celebrate-learning-without-interrupting-practice) and [acceptance rules](../planning-artifacts/prd.md#engagement-and-motivation)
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

Only a fresh acknowledgement displays the brief Finnish status. It names the improvement, the explained correction, or the actual number of full elapsed days for a successful recall check. A reopened summary lists existing awards without repeating the acknowledgement. Static text needs no motion or dismissal.

The integrated branch registers the router and Finnish and English messages, regenerates the API contracts and displays recognition and the award summary in the lesson. Signed requests, a production web build and an isolated upgrade exercised the complete path. The [pilot checklist](school-pilot-checks.md) keeps the physical tablet, screen reader and Finnish family observations open. No external model or real student data was used.

### File List

- `_bmad-output/implementation-artifacts/8-3-celebrate-learning-without-interrupting-practice.md`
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

The signed lesson replay returned no events. Verified day-three and day-nine delays using controlled UTC time. In the browser, a new improvement left Finish usable. Reloading at a strict limit retained the static award without another celebration or an extension control.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 8.3 for the Grade 4 pilot.

### Integration review · 2026-12-27

Integration covered the signed lesson, award history and account changes, along with retry, concurrent delivery, expiry and recovery. A corrected response with maths help can supply the earlier assisted success. Only a distinct first independent response can qualify for XP. A labelled error puzzle earns a badge for valid reasoning and never adds XP. The isolated browser, migration and timing checks are recorded below. Device and family observations remain open.

[Integration results](school-verification.md#epic-8) · [Open pilot checks](school-pilot-checks.md)
