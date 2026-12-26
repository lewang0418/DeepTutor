# Story 5.5: Try a fresh problem after assisted work

Status: done

## Story

As a learner,
I want another chance without a prefilled hint,
So that I can show what I can do independently.

## Acceptance Criteria

**Given** a successful answer after mathematical help
**When** Emma continues
**Then** a fresh validated problem tests the same objective with a distinct problem identity and meaningfully varied quantities or context
**And** no mathematical support opens automatically and optional English remains available.

**Given** a fresh problem has been selected
**When** Emma reconnects before answering
**Then** the same pending problem and assistance state return
**And** no duplicate attempt or new opportunity is created by reconnection.

**Given** the time limit is reached or no validated variation exists
**When** the next task is requested
**Then** a hard stop saves the pending next step for a permitted session
**And** unavailable content leads to safe recovery without broadening the scope or counting a failure.

_References — FR33 · FR27, FR46 · NFR18, NFR20–24 · UX-DR8, 90, 109, 112, 122, 171_

## Tasks / Subtasks

- [x] Check quantity or context variation, no prefilled hint, restored availability of English, time limits and no validated alternative.
- [x] Select another reviewed in-scope problem with a distinct mathematical identity. Preserve pending work on reconnect and do not transfer the earlier hint to the new exercise.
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

A successful assisted answer or verified correction prompts a different approved item on the same goal. Local selection and bounded provider generation share the permissible variants. The pending step survives a hard time stop and reconnect. If no variation is available, the learner can leave with confirmed work intact. Replaying a receipt after Finish cannot restart the learning clock.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/lessons/coaching.py`
- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/school_learning/storage/migrations/005_coaching.sql`
- `deeptutor/school_learning/lessons/turns.py`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `web/features/school-learning/lessons/LessonFeedback.tsx`
- `web/features/school-learning/lessons/StartLesson.tsx`
- `tests/school_learning/integration/test_lesson_coaching.py`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/test_lesson_turns.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/school-learning-exercise.spec.tsx`

## Review

Implementation, independent review and integration checks completed. See the integration results below.

## Remaining acceptance checks

- [ ] Run the real-device interruption and daily-balance cases at the pilot boundary, including the no-variation message.

## Change Log

- 2026-12-26 — Implemented and exercised Story 5.5 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Independent review covered evidence boundaries, recovery and replay. A signed browser session verified correction, new practice and difficulty changes. The device and family checks remain open.

[Integration results](school-verification.md#epic-5) · [Open pilot checks](school-pilot-checks.md)
