# Story 4.9: Read a safe explanation in the exercise

Status: done

## Story

As a learner,
I want to ask for a short explanation while keeping my work visible,
So that I can understand the assigned concept without opening a general chat.

## Acceptance Criteria

**Given** Emma requests help before answering
**When** she selects Vihje
**Then** the first approved portion asks her to reason about equal wholes without giving away the final answer in text, imagery or accessible descriptions
**And** the system records mathematical assistance separately from translation before a subsequent answer is classified.

**Given** an authorised multi-part explanation
**When** the existing turn runtime streams the response
**Then** the first independently validated explanation text appears before the last portion and within five seconds at p95 under WA18
**And** a loader does not count. Dependent fragments wait for validation. Raw model reasoning and internal tool events remain inaccessible.

**Given** a later fragment is unsafe or the assignment narrows mid-turn
**When** delivery or replay is attempted
**Then** the blocked material is withheld from both live and replayed views
**And** Emma retains permitted work and receives an understandable next action. Recheck the real assistance classification from Story 4.5.

_References — FR26–28 · FR24 integration · NFR04, NFR16–20 · WA18, WA22, DR22 · UX-DR7, 86, 97, 99, 108, 122, 149, 178, 201–202. Progressive coaching belongs to Epic 5._

## Tasks / Subtasks

- [x] Test reviewed text, accessible descriptions, unsafe partial responses, after-sequence replay and a changed assignment during delivery.
- [x] Connect Vihje to the shared turn service. Persist and stream independently checked portions, withhold unseen or blocked help, and re-authorise every delivery and replay.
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

The authenticated /ws path enters the host turn application, engine, orchestrator and deep_question capability. A private journal contains reviewed fragment codes. Reauthorisation precedes each live and replayed portion. A response becomes assisted only after approved mathematical content is delivered. Ordinary conversation history and post-turn subscribers receive no private lesson content.

### File List

- `deeptutor/school_learning/lessons/turns.py`
- `deeptutor/school_learning/lessons/generation.py`
- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/tutoring.py`
- `deeptutor/school_learning/storage/migrations/004_lessons.sql`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/useLessonTurn.ts`
- `tests/school_learning/integration/test_lesson_turns.py`
- `tests/school_learning/integration/lesson_support.py`
- `tests/school_learning/test_lesson_generation.py`
- `web/tests/e2e/school-learning-lesson.audit.ts`
- `deeptutor/agents/question/capability.py`
- `deeptutor/api/routers/unified_ws.py`
- `deeptutor/app/service.py`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [x] [Isolated desktop workload](school-workload-verification.md) with one active user and with two learners and a parent.
- [ ] Run the screen-reader and real-provider WA18 checks. A synthetic stream cannot establish provider latency.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.9 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
