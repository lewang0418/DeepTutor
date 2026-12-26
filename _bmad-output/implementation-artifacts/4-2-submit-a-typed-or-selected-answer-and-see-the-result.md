# Story 4.2: Submit a typed or selected answer and see the result

Status: done

## Story

As a learner,
I want to choose or enter a mathematical answer and check it,
So that I know whether I understood the question.

## Acceptance Criteria

**Given** a reviewed short-answer or choice item with a verified answer key
**When** Emma submits using Tarkista
**Then** the server checks the answer against the item’s accepted equivalents and displays local feedback within one second at p95
**And** the result identifies the item and records exactly one first response. For a quantity question that accepts equivalent fractions, 2/6 matches 1/3 and 1/4 does not.

**Given** an empty answer or a task requiring a missing explanation
**When** Emma tries to finish the task
**Then** the interface identifies the missing input and keeps her existing work
**And** it awards no independent reasoning credit for a correct selection alone.

**Given** a wrong response or a technical failure during checking
**When** feedback appears
**Then** a mathematical error receives a constructive next step and a service failure offers retry without marking the answer incorrect
**And** focus and text cues make both outcomes understandable without colour alone.

_References — FR23, FR28 · NFR03, NFR20, NFR22 · WA17 · UX-DR40, 42, 53, 58, 76, 84, 98, 116–117, 128–129, 133, 139–140, 145, 177, 181, 240, 246. Check existing numeric equivalence in deeptutor/learning/grading.py against the reviewed key._

## Tasks / Subtasks

- [x] Cover ⅓, 2/6, 1/4, ambiguous answers, missing explanations, zero denominators and duplicate first answers. Include a keyboard submission.
- [x] Validate either a selected answer or typed quantity against a reviewed key. Keep selection accuracy and reasoning evidence separate. Announce retryable failures without recording mistakes.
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

The local evaluator normalises Finnish decimal commas, fraction glyphs and bounded exact quantities. The general numeric grader tolerates rounded answers, so this task uses exact rational equality. A task asking specifically for numerator one also checks the requested representation.

### File List

- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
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

## Follow-up verification

- [x] Measured WA17 under both workloads on the synthetic desktop. Device verification is still open. [Verified in Epic 7](school-verification.md#epic-7).

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.2 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
