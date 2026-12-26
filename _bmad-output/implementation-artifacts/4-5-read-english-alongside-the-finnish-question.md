# Story 4.5: Read English alongside the Finnish question

Status: done

## Story

As a learner,
I want an optional English translation that keeps the Finnish instructions visible,
So that a language difficulty does not prevent me from solving the mathematics myself.

## Acceptance Criteria

**Given** English is enabled and a reviewed bilingual exercise asks “Kumpi on suurempi, ⅓ vai ¼? Perustele.”
**When** Emma opens English before or during an attempt
**Then** “Which is larger, ⅓ or ¼? Explain your reasoning.” appears alongside the Finnish text with correct language markup
**And** toggling it preserves notation, source, answer and exercise position without revealing a solution.

**Given** two otherwise equal first responses, one with translation alone and one after a recorded mathematical explanation
**When** the attempt service classifies assistance
**Then** translation alone preserves mathematical independence and the explained response is assisted
**And** repeated translation toggles add no attempts, mastery or rewards. Use a recorded assistance fixture until Story 4.9.

**Given** English is disabled or external translation is unavailable or unapproved
**When** Emma opens the exercise or translation fails
**Then** the Finnish original remains usable and a disabled option cannot trigger a request
**And** no unapproved payload is dispatched. If an enabled translation cannot be provided, show an accessible retry or return action.

_References — FR22, FR27, FR46 · NFR10, NFR20, NFR23 · SC07, DR12, DR21 · UX-DR39, 61, 75, 85, 96, 114, 124, 150–151, 172, 179, 200, 245_

## Tasks / Subtasks

- [x] Check both language tags, unchanged notation and draft, disabled English and repeated toggles without answer attempts.
- [x] Render a reviewed English question beside the original Finnish. Omit translations unless enabled and record their use independently of maths help.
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

Reviewed English appears below the original Finnish. Repeated toggles record a single translation flag and preserve the draft. The local translation path performs no external calls. Mathematical help has an independent delivery flag.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonFeedback.tsx`
- `tests/school_learning/integration/test_lesson_session.py`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/test_lesson_turns.py`
- `tests/school_learning/integration/lesson_support.py`
- `tests/school_learning/test_lesson_math.py`
- `web/tests/school-learning-exercise.spec.tsx`
- `web/tests/e2e/school-learning-lesson.audit.ts`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [ ] Have bilingual reviewers confirm notation and grade-level wording on pilot material.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.5 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
