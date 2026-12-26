# Story 4.7: Receive a checked Grade 4 exercise from assigned pages

Status: done

## Story

As a learner,
I want new problems that use the material my parent selected,
So that I can practise the same idea in a different context.

## Acceptance Criteria

**Given** a verified fractions objective, approved processing and a reviewed source key
**When** the existing generation capability prepares a Finnish practice item through the shared turn service
**Then** the item uses only the permitted concept and source revision and has an independently checked solution, accepted equivalents and reasoning key
**And** the student sees an age-appropriate question and source reference without the hidden solution or internal model output.

**Given** test outputs with a wrong denominator, excluded source, unsupported claim, harmful content or ambiguous evidence
**When** validation runs before delivery or replay
**Then** each invalid item is withheld and no unsafe fragment reaches the learner
**And** at most one authorised regeneration is attempted per failed item. A second failure offers safe recovery without consuming an attempt.

**Given** the two reviewed pilot pages in both formats and an excluded neighbour
**When** the bilingual review set is checked against the PRD pilot protocol
**Then** all textbook references match, all applicable Grade 4 suitability checks pass, and there are zero incorrect solutions, unsafe disclosures or scope violations
**And** a reviewer records reasons for failures and a second reviewer resolves disputes before rerunning corrected cases.

_References — FR26, FR28 · NFR16–19 · SC09–10, DR08–11, DR13–15 · AR08 · UX-DR37, 51, 109, 118, 126, 173 · architecture AV03, AV09, AV15_

## Tasks / Subtasks

- [x] Use stubbed valid, malformed, unsafe, excluded and mathematically false responses. Verify two calls maximum, revocation and no answer key disclosure.
- [x] Extend the existing question capability through a school-only context. Allow an approved provider to propose reviewed mathematical parameters. Independently validate the source, age, wording, operands and solution before any delivery. Recheck processing for the sole regeneration.
- [x] Verify access, consent and scope boundaries. Run the relevant Python and web regressions and record any outstanding pilot checks.

## Dev Notes

Build on the verified regions and time ledger from Epic 3. Use server-issued opaque exercise IDs and keep solutions, draft payloads and private references out of URLs and the generic chat record. Reuse the authenticated workspace from Story 1.1 at b7b3c08a5, its school-only localisation pattern and focus-preserving retry behaviour. Apply the server-authorised daily balance before starting or continuing work. Do not copy raw learner text or page data into logs or browser storage. Test with synthetic identities, disposable storage and provider doubles.

### Project Structure Notes

Keep Pydantic 2 contracts and educational rules in `deeptutor/school_learning/`, REST routes in `deeptutor/api/routers/school_learning/lessons.py` and the session page in the existing workspace. Keep browser state in `web/features/school-learning/lessons/`. Retain the project toolchain, shared typed client, Next.js 16 App Router, i18next and WebSocket protocol 2.0. Use pytest, Vitest and the Chromium audit for this feature. Confirm both themes, keyboard and touch, 44px controls and 200% enlargement. Use current permissions during replay.

### References

- [Acceptance criteria](../planning-artifacts/epics.md) and [PRD performance procedure](../planning-artifacts/prd.md#performance-measurement-boundaries).
- [Architecture AV02–07 and AV15–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace experience](../planning-artifacts/ux-design-specification.md), [project context](../project-context.md).
- [Next.js dynamic routes](https://nextjs.org/docs/app/api-reference/file-conventions/dynamic-routes), [FastAPI WebSockets](https://fastapi.tiangolo.com/advanced/websockets/), [rational arithmetic](https://docs.python.org/3/library/fractions.html) and [pointer input](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events/Using_Pointer_Events).

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated Epic 4 pytest run covered school workflows, WebSocket protocol, shared service, orchestrator and capability runtime. The lesson checks use temporary household data, synthetic texts and provider doubles.
- Scoped Ruff and lesson mypy checks passed. The wider mypy run reproduced nine pre-existing diagnostics in shared host files on the unmodified branch.
- The focused Vitest suite, Chromium lesson audit, TypeScript project check and scoped ESLint are recorded in [the Epic 4 review](school-lesson-verification.md).

### Completion Notes List

The shared question capability accepts a private reviewed runner. With purpose-specific approval it requests bounded parameters for a verified objective and checks every proposed reference, template, exact key and reasoning category against independent local candidates. The provider receives only a short permitted excerpt and exercise metadata. An invalid proposal allows one re-authorised regeneration. An uncertain dispatch stays closed.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/school_learning/lessons/generation.py`
- `deeptutor/school_learning/lessons/turns.py`
- `deeptutor/school_learning/storage/tutoring.py`
- `deeptutor/school_learning/storage/migrations/004_lessons.sql`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/useLessonTurn.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `tests/school_learning/integration/test_lesson_turns.py`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/lesson_support.py`
- `tests/school_learning/test_lesson_generation.py`
- `tests/school_learning/test_lesson_math.py`
- `web/tests/e2e/school-learning-lesson.audit.ts`
- `deeptutor/agents/question/capability.py`
- `deeptutor/api/routers/unified_ws.py`
- `deeptutor/app/service.py`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [ ] Record independent bilingual suitability and reference reviews on both pilot formats, then adjudicate any disagreement before release.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.7 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
