# Story 5.2: Clarify the reasoning behind an incorrect answer

Status: done

## Story

As a learner,
I want to explain how I chose my answer,
So that the next step addresses my actual difficulty.

## Acceptance Criteria

**Given** Emma chooses ¼ without an explanation
**When** the response is checked
**Then** she is asked how she decided
**And** no misconception is attributed from the choice alone.

**Given** Emma says four is larger than three so a quarter must be larger
**When** her reasoning is compared with the reviewed key
**Then** the feedback addresses comparing denominators without considering equal wholes
**And** a different explanation does not automatically receive that classification.

**Given** ambiguous reasoning or a disabled history category
**When** the feedback service responds
**Then** it offers a neutral clarification or in-session prompt
**And** it neither diagnoses the child nor persists disallowed observations.

_References — FR29 · DR23 · NFR13, NFR20 · UX-DR8, 64, 76, 116–117, 129_

## Tasks / Subtasks

- [x] Distinguish a bare ¼ choice, the stated four-is-larger misconception, ambiguous wording and a disabled observation category.
- [x] Ask how a learner decided before attributing an error. Accept a specific provisional denominator pattern only on matching explicit reasoning. Keep disallowed history out of durable observations.
- [x] Verify access, consent and scope boundaries. Run the relevant Python and web regressions and record any outstanding pilot checks.

## Dev Notes

Extend the durable lesson and hint service from Epic 4. A hint changes the assistance classification. Translation, an unsuccessful request and a correction must not create another mathematical attempt. Reuse the authenticated workspace from Story 1.1 at b7b3c08a5, its school-only localisation pattern and focus-preserving retry behaviour. Apply the server-authorised daily balance before starting or continuing work. Do not copy raw learner text or page data into logs or browser storage. Test with synthetic identities, disposable storage and provider doubles.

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

- The isolated school and shared-turn checks used synthetic households and provider doubles. SQLite upgrade rollback, TypeScript, rendered interactions and Chromium results are recorded in [the Epic 5 review](school-coaching-verification.md).
- External pilot evidence stays separate from these automated checks.

### Completion Notes List

A bare ¼ prompts Emma to explain her choice. A bounded assertion must identify the actual larger denominator and agree with the selected smaller fraction. The existing teaching scope and quotation checks run against a transient profile. Only a permitted, qualified first response can contribute an observation code. Opting out removes diagnostic wording and raw reasoning from retained work.

### File List

- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/lessons/__init__.py`
- `deeptutor/school_learning/lessons/coaching.py`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonFeedback.tsx`
- `tests/school_learning/integration/test_lesson_coaching.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/school-learning-exercise.spec.tsx`

## Review

Implementation, independent review and integration checks completed. See the integration results below.

## Remaining acceptance checks

- [ ] Have a Finnish reviewer check natural variants, neutral prompts and ambiguous responses in the approved pilot set.

## Change Log

- 2026-12-26 — Implemented and exercised Story 5.2 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Independent review covered evidence boundaries, recovery and replay. A signed browser session verified correction, new practice and difficulty changes. The device and family checks remain open.

[Integration results](school-verification.md#epic-5) · [Open pilot checks](school-pilot-checks.md)
