# Story 5.3: Change the explanation when words are insufficient

Status: done

## Story

As a learner,
I want to see the idea explained another way,
So that I can connect the textbook to something familiar.

## Acceptance Criteria

**Given** a verbal clue has not resolved the difficulty
**When** Emma requests more help
**Then** she can compare equal paper strips in a diagram, count parts in smaller steps and inspect the assigned passage
**And** each of diagram, everyday example, passage and smaller step can be demonstrated without leaving the exercise.

**Given** a model of equal wholes
**When** Emma uses a screen reader or enlarges the display
**Then** an equivalent description communicates the partitioning without disclosing the answer
**And** a keyboard alternative is available for any draggable element.

**Given** an invalid diagram, an excluded passage or revoked provider permission
**When** the next explanation is requested
**Then** the unsafe or unauthorised content is withheld
**And** an available verified alternative or retry is offered without losing the draft or repeating the failed method automatically.

_References — FR24–25, FR31 · BR03 · DR08–15, DR18 · NFR16–19 · UX-DR41, 49, 87, 108, 130, 202, 242–244_

## Tasks / Subtasks

- [x] Check four methods, a bad diagram, a withdrawn reference and a revoked processing grant. Preserve the draft when changing methods.
- [x] Offer equal paper strips, everyday objects, smaller steps and the authorised passage. Use accessible diagrams and a keyboard path. A diagram request may suggest a preference, subject to adult approval.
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

After a verbal cue, Emma can choose two unshaded equal strips, an everyday example, small reasoning steps or the current authorised book passage. An optional provider selects only reviewed wording. Invalid partitions are withheld, alternative methods are explicit and a diagram suggestion requires a separate parental decision. Source resolution follows the exact verified region even when two selections share a printed page.

### File List

- `deeptutor/school_learning/lessons/generation.py`
- `deeptutor/school_learning/lessons/turns.py`
- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/migrations/005_coaching.sql`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonHelp.tsx`
- `web/features/school-learning/lessons/useLessonTurn.ts`
- `tests/school_learning/integration/test_lesson_turns.py`
- `tests/school_learning/integration/test_lesson_coaching.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/e2e/school-learning-lesson.audit.ts`

## Review

Implementation, independent review and integration checks completed. See the integration results below.

## Remaining acceptance checks

- [ ] Verify passage reading, diagram descriptions and method changes across the supported screen-reader and physical tablet matrix.

## Change Log

- 2026-12-26 — Implemented and exercised Story 5.3 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Independent review covered evidence boundaries, recovery and replay. A signed browser session verified correction, new practice and difficulty changes. The device and family checks remain open.

[Integration results](school-verification.md#epic-5) · [Open pilot checks](school-pilot-checks.md)
