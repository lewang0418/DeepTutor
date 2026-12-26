# Story 5.4: Correct a mistake and explain what changed

Status: done

## Story

As a learner,
I want to revise my work after feedback,
So that I can show the difference between my first idea and my new reasoning.

## Acceptance Criteria

**Given** a permitted first attempt followed by a corrected comparison and explanation
**When** Emma submits the revision
**Then** the original, correction and explanation remain distinguishable under the applicable retention policy
**And** the correction is linked to the original and never becomes another independent first response.

**Given** a labelled error puzzle or an ordinary mistake
**When** Emma explains why the equal parts matter in words or a drawing
**Then** feedback identifies the specific improvement without blame or pressure
**And** an unsupported correction invites further reasoning without claiming success.

**Given** a lost correction acknowledgement
**When** the device repeats the same request
**Then** one correction is returned and no duplicate evidence is created
**And** a changed submission under the same ID is rejected.

_References — FR32 · BR02, BR07 · NFR13, NFR20, NFR22 · UX-DR64, 88–89, 116–117, 126, 129_

## Tasks / Subtasks

- [x] Exercise a supported comparison and puzzle correction, an unresolved drawing, duplicate acknowledgement and changed submission.
- [x] Keep the original response immutable. Record each revision with an explicit reference, feedback on the strategy and a distinct confirmation. Never count correction as independent success.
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

Corrections retain the original opaque attempt reference even after the original expires. A revised answer must include supported reasoning on a comparison. Freehand work that cannot establish reasoning invites clarification. A checked model or approved explanation receives specific feedback. The puzzle test confirms the verified solution and printed page, and lost acknowledgements reuse the same identity without replaying recognition.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/school_learning/lessons/coaching.py`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/school_learning/lessons/__init__.py`
- `deeptutor/school_learning/storage/migrations/005_coaching.sql`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonFeedback.tsx`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `tests/school_learning/integration/test_lesson_coaching.py`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/school-learning-exercise.spec.tsx`

## Review

Implementation, independent review and integration checks completed. See the integration results below.

## Remaining acceptance checks

- [ ] Obtain the pilot reviewer decision on corrective feedback, explanation coverage and handwritten examples.

## Change Log

- 2026-12-26 — Implemented and exercised Story 5.4 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Independent review covered evidence boundaries, recovery and replay. A signed browser session verified correction, new practice and difficulty changes. The device and family checks remain open.

[Integration results](school-verification.md#epic-5) · [Open pilot checks](school-pilot-checks.md)
