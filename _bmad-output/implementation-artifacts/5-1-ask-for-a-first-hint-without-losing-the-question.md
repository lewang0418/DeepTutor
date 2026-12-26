# Story 5.1: Ask for a first hint without losing the question

Status: done

## Story

As a learner,
I want a small clue when I am stuck,
So that I can still work out the answer myself.

## Acceptance Criteria

**Given** a Finnish question comparing ⅓ and ¼
**When** Emma requests Vihje before answering
**Then** the first prompt asks her to split equal-sized wholes into equal parts and compare one piece from each
**And** no final answer appears in either language, diagram labels or accessible descriptions.

**Given** a partially written answer
**When** Emma opens and dismisses help by touch or keyboard
**Then** the question and draft remain in place and focus returns to the trigger
**And** a displayed mathematical hint is associated with this exercise before grading.

**Given** English translation alone or a failed hint request
**When** Emma submits without receiving mathematical help
**Then** neither event is counted as a mathematical hint
**And** a replayed delivered hint is recorded only once.

_References — FR24, FR29 · DR12, DR22 · NFR18–20 · UX-DR7–8, 41, 62, 86, 97, 108, 122, 178, 201_

## Tasks / Subtasks

- [x] Test bilingual equal-whole prompts, a pending draft, closing help, retries, successful delivery once and a failed request.
- [x] Extend the validated hint command with first-step scaffolding and focus return. Reveal neither the comparison result nor a hidden conclusion in accessible text.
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

The first Vihje asks Emma to divide two equal strips and compare one piece from each. Finnish and English portions contain no solution. The shared turn journal marks delivery once and rechecks the approved source and time on replay. Closing help with Escape restores keyboard focus. A failed or untranslated request never substitutes for delivered mathematical help.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/lessons/turns.py`
- `deeptutor/school_learning/lessons/generation.py`
- `deeptutor/school_learning/storage/migrations/005_coaching.sql`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonHelp.tsx`
- `web/features/school-learning/lessons/useLessonTurn.ts`
- `tests/school_learning/integration/test_lesson_turns.py`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/e2e/school-learning-lesson.audit.ts`

## Review

Implementation, independent review and integration checks completed. See the integration results below.

## Remaining acceptance checks

- [ ] Repeat the two-language disclosure check with physical assistive technology and the pilot reviewers.

## Change Log

- 2026-12-26 — Implemented and exercised Story 5.1 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Independent review covered evidence boundaries, recovery and replay. A signed browser session verified correction, new practice and difficulty changes. The device and family checks remain open.

[Integration results](school-verification.md#epic-5) · [Open pilot checks](school-pilot-checks.md)
