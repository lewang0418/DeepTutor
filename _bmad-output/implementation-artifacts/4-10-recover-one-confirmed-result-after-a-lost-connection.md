# Story 4.10: Recover one confirmed result after a lost connection

Status: done

## Story

As a learner,
I want to retry safely when checking an answer or requesting help fails,
So that I never lose a confirmed result or get counted twice.

## Acceptance Criteria

**Given** the server commits an attempt but its acknowledgement is lost
**When** the tablet retries with the original submission ID while another retry is in flight
**Then** the server returns the original authorised result or pending state and persists one attempt with one set of academic effects
**And** reusing the ID with different content produces a conflict. Recheck with actual mastery and reward consumers when implemented.

**Given** the browser disconnects during an explanation or assessment
**When** Emma reconnects or reopens the lesson after a server restart
**Then** the client reconciles pending submissions and subscribes from the confirmed replay cursor without restarting a turn solely due to disconnect
**And** earlier results, permitted drafts and consumed time survive. A revoked user receives no result or replay.

**Given** an AI or embedding provider times out or access is revoked before a retry
**When** Emma returns to the activity
**Then** the UI offers recovery for eligible failures and preserves saved work without registering a wrong answer
**And** an unapproved retry sends no student data. Uncertain provider effects are reconciled before redispatch.

_References — FR21, FR46 · NFR05, NFR10, NFR21–24, NFR28 · WA23–25, WA28 · API12–15 · UX-DR50, 111, 133, 168, 171, 214–215, 260, 262_

## Tasks / Subtasks

- [x] Exercise concurrent lost acknowledgements, reused IDs, another learner, a provider timeout and late revocation. Keep replay free from academic side effects.
- [x] Resolve repeated submissions and help requests by original identifiers. Reject changed content and stale writes. Reconcile confirmed attempts and restore the stream cursor after interruption. Never restart uncertain calls automatically.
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

Scoped submission identifiers and content digests settle a confirmed answer once, in the same transaction as the academic hook. Replayed results omit transient celebration events. The shared client resumes by turn ID and sequence number. Unconfirmed provider dispatches are quarantined and a checked local exercise is available.

### File List

- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/lessons/turns.py`
- `deeptutor/school_learning/storage/tutoring.py`
- `deeptutor/school_learning/storage/migrations/004_lessons.sql`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/useLessonDraft.ts`
- `web/features/school-learning/lessons/useLessonTurn.ts`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `tests/school_learning/integration/test_lesson_turns.py`
- `tests/school_learning/integration/test_lesson_session.py`
- `tests/school_learning/integration/test_lesson_routes.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/school-learning-exercise.spec.tsx`
- `web/tests/e2e/school-learning-lesson.audit.ts`
- `deeptutor/agents/question/capability.py`
- `deeptutor/api/routers/unified_ws.py`
- `deeptutor/app/service.py`

## Review

Implementation and independent review completed. See the integration results below.

## Follow-up verification

- [x] The signed lesson replay retained one response, one academic result and one eligible award. Restart, account switching and repeated delivery preserved the balances. [Verified in Epic 8](school-verification.md#epic-8).

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.10 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
