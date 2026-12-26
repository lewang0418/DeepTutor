# Story 4.4: Check the original textbook while answering

Status: done

## Story

As a learner,
I want to look back at the printed material without leaving my exercise,
So that I can compare the problem with my textbook.

## Acceptance Criteria

**Given** an answer in progress for printed page 42 at PDF position 5
**When** Emma chooses Näytä kirja
**Then** the viewer opens the correct permitted original region and identifies its printed number
**And** closing the viewer restores the question, answer, selection and keyboard focus. Repeat against a verified photograph.

**Given** a neighbouring page or another section of the same page lies outside the assignment
**When** the viewer requests that material directly, from history or through search
**Then** no excluded text, image, thumbnail or unrestricted original is returned
**And** narrowing the scope during inspection removes inaccessible material without resetting the daily balance.

_References — FR21, FR23 · FR19–20 integration · NFR17–18 · SC10 · UX-DR38, 51, 83, 107, 109, 197, 203, 229–230, 248_

## Tasks / Subtasks

- [x] Check page 42 in a permitted PDF and photograph, a missing region, narrowed scope and keyboard return to the answer.
- [x] Open the existing scoped viewer with the current exercise source. Preserve the mounted draft on narrow and wide layouts. Restore the control after viewing and clear access on revocation.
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

The viewer receives a page ID and scope version from the exercise. Closing by keyboard restores focus to Näytä kirja. Tests create a protected red crop on PDF position five, printed page 42, and independently exercise verified photograph regions, adjacent exclusions and stale references.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/api/routers/school_learning/lessons.py`
- `web/features/school-learning/lessons/common.ts`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/ExerciseWorkspace.tsx`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/test_lesson_session.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/school-learning-exercise.spec.tsx`
- `web/tests/e2e/school-learning-lesson.audit.ts`

## Review

Implementation and independent review completed. See the integration results below.

## Remaining acceptance checks

- [ ] Confirm the protected scans and photographs supplied for the family pilot.

## Change Log

- 2026-12-26 — Implemented and exercised Story 4.4 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Reviewed current scope, time, consent, keyboard and screen-reader labels, retries, expiry and recovery with signed synthetic users. Confirmed all code and isolated checks for this story. Manual acceptance remains tracked separately.

[Integration results](school-verification.md#epic-4) · [Open pilot checks](school-pilot-checks.md)
