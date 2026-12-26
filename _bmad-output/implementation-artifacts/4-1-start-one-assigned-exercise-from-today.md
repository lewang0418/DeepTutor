# Story 4.1: Start one assigned exercise from Today

Status: done

## Story

As a learner,
I want to open my current task in one action,
So that I can begin without an adult setting up the lesson.

## Acceptance Criteria

**Given** Emma has a published assignment with a reviewed Finnish exercise on a verified page and time remaining
**When** she selects Start on Today
**Then** one session opens with the subject, topic, printed page, child-readable objective, task count and one question
**And** the learner sees neither an empty chat prompt nor provider settings. Repeating Start returns the active session.

**Given** Emma opens the school workspace cold or selects an already loaded lesson
**When** the WA15 and WA16 benchmarks run
**Then** p95 time to usable controls is at most three seconds and loaded lesson navigation at most one second
**And** pending, unavailable, unassigned and completed states are distinguishable without losing workspace navigation.

**Given** the assignment has been narrowed, revoked or the daily stop has been reached
**When** Emma follows a saved lesson URL
**Then** only currently permitted activity can open
**And** a blocked request shows a safe next action without exposing old content or starting a new allowance.

_References — FR21 · NFR01–02, NFR24 · BR05 · UX-DR1–3, 7, 35–37, 46–47, 59, 74, 81–82, 94, 104–105, 137–138, 146–148, 155–164, 182, 208–209, 213_

## Tasks / Subtasks

- [x] Exercise repeated starts, revoked and narrowed references, direct URLs, loading and hard limits.
- [x] Start one session from a live assignment and render its first verified problem in the existing workspace. Resolve the current source, grant, version and remaining time before each use. Keep the answer key server-side.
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

Today resolves all current objectives in one private request. A unique active-session index protects repeated starts, and the workspace authorises each opaque session against the live assignment, verified region, learner and day ledger. Six checked activities form the normal plan for each objective.

### File List

- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/storage/migrations/004_lessons.sql`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/StartLesson.tsx`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/test_lesson_routes.py`
- `tests/school_learning/integration/test_lesson_session.py`
- `tests/school_learning/integration/test_lesson_migration.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/app/(workspace)/school/learn/[sessionId]/page.tsx`
- `web/tests/school-learning-exercise.spec.tsx`
- `web/tests/e2e/school-learning-lesson.audit.ts`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [x] [Isolated desktop workload](school-workload-verification.md) with one active user and with two learners and a parent.
- [ ] Complete WA15 and WA16 on the physical pilot devices. The browser audit uses synthetic endpoints.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.1 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
