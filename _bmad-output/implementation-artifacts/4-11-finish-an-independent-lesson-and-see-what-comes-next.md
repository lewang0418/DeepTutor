# Story 4.11: Finish an independent lesson and see what comes next

Status: done

## Story

As a learner,
I want a clear end to my session with saved progress and remaining work,
So that I know what I completed and where to return.

## Acceptance Criteria

**Given** Emma finishes an exercise or reaches the daily limit
**When** the summary opens
**Then** it shows confirmed completed and remaining work, a specific truthful acknowledgement and the next permitted action
**And** it distinguishes completion from mastery. Strict mode allows only Finish at the limit, flexible mode allows voluntary continuation and limited extension enforces the configured maximum across devices.

**Given** the supported browser matrix and both workspace themes
**When** the lesson runs by touch alone on a tablet and through keyboard and screen-reader paths using equivalent inputs
**Then** the learner can start, answer, inspect the source, get help and finish with visible focus, accessible mathematics and status announcements
**And** at 200% enlargement and after rotation no required control or draft is lost. Verify both themes, reduced motion and contrast, and record applicable WCAG 2.2 AA results.

**Given** a synthetic session with two completed exercises and one remaining, including a Finnish prompt viewed in English
**When** Emma finishes and reopens the summary after reconnecting
**Then** the summary still shows two completed and one remaining with the correct next permitted action
**And** the translation adds no attempts or mathematical help. The [family pilot release check](../planning-artifacts/prd.md#pilot-verification-checklist) remains pending.

_References — FR21–23, FR26–28, FR46 · NFR24–26, NFR28 · SC12 · UX-DR43, 46–47, 66, 92, 100, 110, 112, 119, 134–135, 141–142, 150–154, 165–176, 206, 209, 223–250, 251, 254–257, 259_

## Tasks / Subtasks

- [x] Exercise early finish and return, a completed session, time boundaries, translation, two confirmed results and one pending question.
- [x] Show a truthful summary from server-confirmed outcomes. Separate completed tasks from academic attainment and respect strict, limited and voluntary continuation rules.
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

Summaries present confirmed completion and remaining work without inferring mastery. Finish settles API-only activity without stopping a different active device. Strict limits withhold the task, flexible continuation requires a choice and limited continuation uses the server allowance. The browser checks include rotation, CSS enlargement, keyboard focus, touch targets and both theme families.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonFeedback.tsx`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/test_lesson_session.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/school-learning-exercise.spec.tsx`
- `web/tests/e2e/school-learning-lesson.audit.ts`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [ ] Complete the supported browser, physical tablet, assistive-technology and WCAG 2.2 AA matrix. Record the separate family pilot release check.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.11 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
