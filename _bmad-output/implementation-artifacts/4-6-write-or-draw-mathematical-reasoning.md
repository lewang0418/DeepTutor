# Story 4.6: Write or draw mathematical reasoning

Status: done

## Story

As a tablet learner,
I want to handwrite an answer or draw a model and edit it before submission,
So that I can explain a solution in a way that suits the task.

## Acceptance Criteria

**Given** a verified exercise accepts handwriting or a drawn explanation
**When** Emma writes a fraction with a stylus and draws equal strips with a finger on separate pilot items
**Then** each response can be reviewed, changed, undone, redone and submitted as a protected answer
**And** the submitted representation remains available for authorised review against the correct item.

**Given** typed text and strokes coexist in a draft
**When** Emma switches input modes, rotates the tablet, opens the source, toggles translation and resumes a confirmed save
**Then** both inputs remain intact with the same relative geometry
**And** the UI offers a keyboard-operable alternative when educationally equivalent. Any drag action has a non-drag alternative.

**Given** an ambiguous drawing or uncertain handwriting interpretation
**When** assessment cannot establish the intended meaning
**Then** the result remains unresolved and Emma can clarify it without losing her original
**And** no unsupported verdict or evidence is recorded. Any external interpretation requires current purpose-specific permission.

_References — FR23, FR28, FR46 · WA07, WA09, WA11 · BR03 · UX-DR40, 52–55, 57, 63, 89, 107, 113, 231, 244, 252–254_

## Tasks / Subtasks

- [x] Exercise editing, pointer cancellation, rotation and draft recovery. Check malformed coordinates, unsupported interpretation and the reasoning opt-out.
- [x] Capture bounded, resolution-independent pointer strokes and structured fraction drawings. Supply undo, redo, accessible alternatives and confirmation for unclear writing. Store only authorised answers and explanations.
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

Bounded vector strokes retain relative geometry across display sizes. Editable fraction strips provide a keyboard equivalent. Submitted drawings stay tied to the exact exercise. Freehand interpretation stays unresolved until the learner clarifies it. A reasoning opt-out removes saved explanations, strokes and structured models.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/school_learning/lessons/__init__.py`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/DrawingArea.tsx`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonFeedback.tsx`
- `web/features/school-learning/lessons/useLessonDraft.ts`
- `tests/school_learning/integration/test_lesson_session.py`
- `tests/school_learning/integration/test_lesson_routes.py`
- `tests/school_learning/integration/lesson_support.py`
- `tests/school_learning/test_lesson_math.py`
- `web/tests/school-learning-exercise.spec.tsx`
- `web/tests/e2e/school-learning-lesson.audit.ts`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [ ] Verify physical stylus and assistive-technology use on the pilot matrix. The automated checks use simulated pen and touch input.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.6 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
