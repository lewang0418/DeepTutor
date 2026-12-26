# Story 4.8: Explain a comparison and spot a mathematical mistake

Status: done

## Story

As a learner,
I want my reasoning to count even when I use a drawing or different wording,
So that I can show why a fraction comparison works.

## Acceptance Criteria

**Given** an item comparing half of one loaf with a quarter of another whose sizes are unspecified
**When** Emma explains that the relative sizes of the loaves matter
**Then** an equivalent valid written explanation or drawing is accepted against the reasoning key
**And** a contradictory explanation containing matching keywords does not pass. Insufficient evidence stays unresolved.

**Given** a reviewed false comparison used in a correction exercise
**When** Emma sees the item and submits her correction
**Then** the false claim appears only inside a clearly labelled “Spot the mistake” task
**And** the verified solution and feedback show the correct comparison and assigned reference. The same false claim is blocked as ordinary teaching content.

**Given** an everyday comparison involving two equal paper strips
**When** Emma submits a model or explanation
**Then** the feedback distinguishes the selected answer from the reasoning she actually demonstrated
**And** no assessment relies solely on keyword overlap, an AI self-rating or the learner’s confidence.

_References — FR23, FR26, FR28 · NFR16–20 · BR02–04 · UX-DR42, 49, 77, 89, 131, 242–244. Later stories consume these results for correction and mastery._

## Tasks / Subtasks

- [x] Check the loaf-size example and equal strips, valid alternate expressions and diagrams, contradictions and unresolved evidence.
- [x] Grade the relationship and its justification separately for equal and unknown wholes. Accept equivalent explanations and structured drawings. Show false statements only in a clearly labelled error puzzle with an independent key.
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

Accepted statements and equivalent structured fractions establish a checked explanation. An incomplete drawing or contradictory sentence cannot obtain reasoning credit. The unknown-size loaf question requires evidence about whole sizes. The false comparison is restricted to the explicitly labelled correction puzzle.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/DrawingArea.tsx`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonFeedback.tsx`
- `tests/school_learning/integration/test_lesson_session.py`
- `tests/school_learning/integration/test_lesson_routes.py`
- `tests/school_learning/integration/lesson_support.py`
- `tests/school_learning/test_lesson_math.py`
- `web/tests/school-learning-exercise.spec.tsx`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [ ] Review representative alternative Finnish wording with the pilot teachers or reviewers.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.8 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
