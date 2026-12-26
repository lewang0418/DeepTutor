# Story 6.2: See the difference between remembering and understanding

Status: done

## Story

As a learner,
I want recognition for recall and explanation,
So that I know what I still need to demonstrate.

## Acceptance Criteria

**Given** an objective with no qualifying observations
**When** Emma opens its indicator
**Then** untested is distinct from an assessed objective with insufficient evidence
**And** a parent-selected goal does not grant a level.

**Given** one correct independent recall
**When** the same prompt is repeated and then a distinct recall succeeds independently
**Then** only the second distinct qualifying prompt establishes Level 1 Remember
**And** the rubric version and supporting outcomes can be reproduced from permitted history.

**Given** Level 1 is established
**When** Emma independently explains the relationship and why it holds without contradiction
**Then** one valid explanation or equivalent drawing establishes Level 2 Understand
**And** a correct choice alone stays at Level 1 and ambiguous reasoning invites another prompt.

_References — FR34–36 · ML1–2, ML4, ML6 · DR27 · NFR20 · UX-DR45, 65, 121, 132, 143, 216_

## Tasks / Subtasks

- [x] Compare repeated and distinct recalls. Test a valid explanation, unsupported choice and ambiguous drawing.
- [x] Evaluate each first response chronologically under a versioned rubric. Require independent correct recall on two different problems before a valid independent explanation can show understanding.
- [x] Label untested and assessed objectives separately. Indicate the next missing evidence.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Keep the legacy weighted score in deeptutor/learning/mastery.py unchanged. Consume only reviewed reasoning from Story 4.8. See [Story 6.1](6-1-distinguish-independent-work-from-aided-practice.md) for the preceding work. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/mastery/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-62-see-the-difference-between-remembering-and-understanding) and [acceptance rules](../planning-artifacts/prd.md#knowledge-mastery-and-retention)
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

Version 1 of the rubric requires distinct independent recalls, then a verified explanation. An unattempted objective, an insufficient result and a demonstrated level are three separate states. The target affects the next practice recommendation only.

Signed synthetic households used the family router, isolated storage and guardian links. The assignment, clock and lesson fixtures exercised the shared interfaces. The lesson hooks, Today links, route index, translations, cleanup and contracts were connected during integration. Educational review and observed family results are open release checks.

### File List

- `_bmad-output/implementation-artifacts/6-2-see-the-difference-between-remembering-and-understanding.md`
- `deeptutor/api/routers/school_learning/mastery.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/contracts/mastery.py`
- `deeptutor/school_learning/domain/evidence.py`
- `deeptutor/school_learning/domain/mastery.py`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_outcome_routes.py`
- `tests/school_learning/outcomes/test_rubric.py`
- `web/features/school-learning/mastery/MasteryIndicator.tsx`
- `web/features/school-learning/mastery/messages.ts`
- `web/features/school-learning/mastery/usePrivateReport.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-mastery.audit.ts`
- `web/tests/school-mastery.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Replayed a repeated prompt, translated recall, aided success, unsupported choice and ambiguous explanation. No unsupported answer advanced a level.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 6.2 for the Grade 4 pilot.

### Integration review · 2026-12-27

Independent integration review covered current and revoked authority, evidence thresholds, recovery and browser behaviour. The controlled time checks use synthetic data. Educational and device checks remain open.

[Integration results](school-verification.md#epic-6) · [Open pilot checks](school-pilot-checks.md)
