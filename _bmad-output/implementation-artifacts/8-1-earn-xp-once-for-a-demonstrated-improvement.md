# Story 8.1: Earn XP once for a demonstrated improvement

Status: done

## Story

As a learner,
I want my first independent success after supported practice to count once,
So that I can recognise my progress even when a connection fails.

## Acceptance Criteria

**Given** an assisted success followed by the first correct, independent initial answer on a distinct comparable problem for that objective
**When** the qualifying improvement is confirmed
**Then** the server records 10 XP once for that learner and objective with the qualifying evidence reference
**And** a translated instruction alone preserves independence and elapsed screen time alone earns nothing.

**Given** two devices retry the same qualifying submission after a lost acknowledgement
**When** the result is reconciled and replayed
**Then** one attempt, one applicable mastery update and one XP award remain
**And** a starting balance of 20 XP rises to 30 XP and stays there after replay, restart and a second qualifying pair for the same objective. No other account changes.

**Given** an unvalidated result, failed transaction or duplicate event
**When** the award path is exercised
**Then** no provisional or partial XP becomes visible
**And** a subsequent authorised retry can complete a valid transaction exactly once.

_References — FR39, FR42 · BR01 · NFR20–22 · WA25 · UX-DR65, 91, 110, 120, 131_

## Tasks / Subtasks

- [x] Simulate two devices submitting comparable pairs with lost acknowledgements and retries. Check rollback and restart.
- [x] Within the assessment transaction, store one 10 XP improvement for the first independent correct answer following comparable supported success. Associate the award with its qualifying facts.
- [x] Expose the learner’s balance with the earned objective.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Use a unique learner, objective and award-type key. Never count the delayed or self-reported result as an improvement. Use the shared lesson contracts and existing authenticated workspace from Story 1.1. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/rewards/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-81-earn-xp-once-for-a-demonstrated-improvement) and [acceptance rules](../planning-artifacts/prd.md#engagement-and-motivation)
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

The lesson transaction records a validated response, computes its permitted evidence and persists one improvement row with both attempt references. The qualifying pair must use distinct questions on one objective, concept and difficulty. Vocabulary recall is separate from application. An English instruction alone preserves independence. A parent matching previously observed teaching updates the saved award without replaying learner feedback.

The integrated branch registers the router and Finnish and English messages, regenerates the API contracts and displays recognition and the award summary in the lesson. Signed requests, a production web build and an isolated upgrade exercised the complete path. The [pilot checklist](school-pilot-checks.md) keeps the physical tablet, screen reader and Finnish family observations open. No external model or real student data was used.

### File List

- `_bmad-output/implementation-artifacts/8-1-earn-xp-once-for-a-demonstrated-improvement.md`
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
- `deeptutor/api/routers/school_learning/__init__.py`
- `deeptutor/school_learning/application/scoped_sources.py`
- `deeptutor/school_learning/mastery.py`
- `deeptutor/school_learning/recovery/policy.py`
- `deeptutor/school_learning/recovery/__init__.py`
- `tests/school_learning/integration/test_award_recovery.py`
- `tests/school_learning/outcomes/test_retention.py`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Two concurrent submissions of one response advanced a 20 XP balance to 30 XP exactly once. Reopening the database, a new pair and additional retries retained 30 XP. Tested a forced write failure and complete rollback before an authorised retry. Added a clock-reversal regression to prevent future awards appearing before their evidence is current.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 8.1 for the Grade 4 pilot.

### Integration review · 2026-12-27

Integration covered the signed lesson, award history and account changes, along with retry, concurrent delivery, expiry and recovery. A corrected response with maths help can supply the earlier assisted success. Only a distinct first independent response can qualify for XP. A labelled error puzzle earns a badge for valid reasoning and never adds XP. The isolated browser, migration and timing checks are recorded below. Device and family observations remain open.

[Integration results](school-verification.md#epic-8) · [Open pilot checks](school-pilot-checks.md)
