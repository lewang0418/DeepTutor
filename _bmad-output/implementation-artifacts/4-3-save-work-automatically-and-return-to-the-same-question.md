# Story 4.3: Save work automatically and return to the same question

Status: done

## Story

As a learner,
I want my answer to survive interruptions,
So that I can pick up where I stopped.

## Acceptance Criteria

**Given** an in-progress answer
**When** Emma edits it and the save succeeds
**Then** saving changes to saved only on server acknowledgement, within two seconds at p95 under WA19
**And** resuming after browser closure, server restart or a device switch restores the confirmed draft, exercise and earlier results without manual saving.

**Given** Emma has an unsent change when the connection drops
**When** she remains on the page and reconnects
**Then** the draft stays visible in memory, shows an unconfirmed state and can be saved after reauthorisation
**And** a late save from another device cannot silently overwrite a newer revision. Closing the page guarantees recovery only of confirmed work.

**Given** a previously saved exercise is no longer permitted
**When** Emma resumes
**Then** the client removes inaccessible state and reloads the authorised assignment
**And** stale drafts and results are not revealed even through browser history or account switching.

_References — FR21, FR46 · NFR05, NFR14, NFR21–24 · WA12, WA19, WA23–24 · UX-DR50, 60, 95, 106, 111, 171, 196, 198, 214, 260, 262_

## Tasks / Subtasks

- [x] Simulate overlapping devices, network loss and reconnection, learner changes, stale drafts, approved fields only.
- [x] Debounce and serialize draft writes. Apply optimistic revisions to all protected answers, show confirmation only on acknowledgement and retain unconfirmed edits in memory. Re-authorise on resume.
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

The browser serialises debounced saves against the latest confirmed revision. A late save can only repeat the exact previous content or trigger an explicit conflict. Pending changes stay in memory and reconnect retries the open task. Closed tabs recover confirmed work only.

### File List

- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/storage/migrations/004_lessons.sql`
- `deeptutor/school_learning/lessons/__init__.py`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/useLessonDraft.ts`
- `tests/school_learning/integration/test_lesson_session.py`
- `tests/school_learning/integration/test_lesson_routes.py`
- `tests/school_learning/integration/test_lesson_migration.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/school-learning-exercise.spec.tsx`
- `web/tests/e2e/school-learning-lesson.audit.ts`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [x] [Isolated desktop workload](school-workload-verification.md) with one active user and with two learners and a parent.
- [ ] Measure WA19 with the approved device and concurrent-user configurations.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.3 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
