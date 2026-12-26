# Story 6.1: Distinguish independent work from aided practice

Status: done

## Story

As a learner,
I want my progress to reflect how I solved a problem,
So that I can see when I needed less help.

## Acceptance Criteria

**Given** distinct questions with accurate, translated, assisted and corrected answers
**When** Emma reviews the results
**Then** each first submission has one outcome and its own assistance classification
**And** translation alone preserves independence while a prior mathematical hint, worked solution or recorded adult teaching makes it assisted.

**Given** two correct first responses A and B in one observed session with only translation in the app
**When** the linked parent records teaching before A and no teaching before B using the opaque IDs from the authorised parent evaluation view on the local sheet
**Then** A is assisted and B independent, yielding exactly one independent success
**And** replaying either record leaves both outcomes and counts unchanged. Teaching after B does not change B.

**Given** an observed first response with no known mathematical assistance
**When** the observation is missing, unsure or conflicting
**Then** independence remains unresolved with zero independent credit and no improvement XP
**And** an unauthorised or mismatched report is rejected without changing evidence. A negative report cannot override a recorded hint.

**Given** the same response is replayed with XP, a self-report or a correction
**When** the evidence history is recalculated
**Then** none adds a qualifying first response
**And** a permitted correction remains distinct as ML8 and assisted success can still contribute to practice accuracy.

_References — FR35–36 · ML1, ML4, ML6, ML8 · BR01 · NFR13, NFR20, NFR22 · UX-DR65, 110, 125, 131_

## Tasks / Subtasks

- [x] Exercise translation, mathematical help, two observed submissions, missing and contradictory flags, duplicate correction and revoked parent access.
- [x] Persist only authorised assessment facts. Resolve the first response and support status from trusted server events. Reconcile local observations by opaque attempt ID under current authorisation.
- [x] Add the local pilot evaluation view, limited to problem labels, references and the prior teaching decision.
- [x] Check current authorisation, scope and retention. Run focused Python and browser checks, then record integration or pilot gaps.

## Dev Notes

Use the lesson submission transaction and caregiver permissions. Keep observations and submitted answers out of provider payloads. Use the shared lesson contracts and existing authenticated workspace from Story 1.1. Preserve the Classic and Modern layouts, keyboard focus and the 44px student target minimum established in b7b3c08a5. Use synthetic data, UTC clocks and isolated homes.

### Project Structure Notes

Keep educational rules and short transactions in `deeptutor/school_learning/`, routes in `deeptutor/api/routers/school_learning/` and views in `web/features/school-learning/mastery/`. Use the existing Python 3.11, Pydantic 2, FastAPI, SQLite, Next 16, React 19 and i18next stack. Do not change upstream learning stores. The generated contracts were verified at integration.

### References

- [Approved story](../planning-artifacts/epics.md#story-61-distinguish-independent-work-from-aided-practice) and [acceptance rules](../planning-artifacts/prd.md#knowledge-mastery-and-retention)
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

The learner’s first response and each correction have separate identities. The parent records only prior adult teaching on the observed answer. Translation preserves independence and any recorded mathematical help takes precedence. Assessment rows and requests obey retention and cascade on deletion.

Signed synthetic households used the family router, isolated storage and guardian links. The assignment, clock and lesson fixtures exercised the shared interfaces. The lesson hooks, Today links, route index, translations, cleanup and contracts were connected during integration. Educational review and observed family results are open release checks.

### File List

- `_bmad-output/implementation-artifacts/6-1-distinguish-independent-work-from-aided-practice.md`
- `deeptutor/api/routers/school_learning/mastery.py`
- `deeptutor/school_learning/application/mastery.py`
- `deeptutor/school_learning/contracts/mastery.py`
- `deeptutor/school_learning/domain/evidence.py`
- `deeptutor/school_learning/mastery.py`
- `deeptutor/school_learning/storage/evidence.py`
- `deeptutor/school_learning/storage/migrations/006_mastery.sql`
- `tests/school_learning/outcomes/conftest.py`
- `tests/school_learning/outcomes/test_evidence.py`
- `tests/school_learning/outcomes/test_outcome_routes.py`
- `tests/school_learning/outcomes/test_pilot_evaluation.py`
- `web/app/(workspace)/school/parent/evaluation/page.tsx`
- `web/features/school-learning/mastery/Evaluation.tsx`
- `web/features/school-learning/mastery/messages.ts`
- `web/features/school-learning/mastery/usePrivateReport.ts`
- `web/tests/e2e/fixtures/school-results.ts`
- `web/tests/e2e/school-mastery.audit.ts`
- `web/tests/school-evaluation.spec.tsx`

## Senior Developer Review (AI)

2026-12-26 · Self-review on `feat/school-mastery`. Independent integration review and verification recorded below.

Restricted matching to current report and student-data permissions and retained observed submissions. Removed unused session and assignment references from each response. Test coverage includes revoked access, conflicting matches, export minimisation, failed migration rollback and unsupported corrections after deletion.

## Change Log

- 2026-12-26 — Implemented and checked the school-specific changes. See the integrated checks below and the open pilot checklist for release gates.

- 2026-12-26 — Prepared Story 6.1 for the Grade 4 pilot.

### Integration review · 2026-12-27

Independent integration review covered current and revoked authority, evidence thresholds, recovery and browser behaviour. The controlled time checks use synthetic data. Educational and device checks remain open.

[Integration results](school-verification.md#epic-6) · [Open pilot checks](school-pilot-checks.md)
