# Story 5.6: Step down after two comparable errors and return after success

Status: done

## Story

As a learner,
I want simpler practice when I repeatedly struggle,
So that I can build back up to the original challenge.

## Acceptance Criteria

**Given** two distinct comparable problems for the same objective and difficulty
**When** the first independent response on each is incorrect
**Then** the next problem is simpler and within the assigned objective
**And** one error, a duplicate, a correction, an assisted error or an unrelated problem cannot supply the second qualifying error.

**Given** an independent success between two comparable errors
**When** the later error occurs
**Then** the earlier sequence is broken
**And** translation alone does not disqualify an otherwise independent response.

**Given** simpler practice is active
**When** Emma succeeds with a hint and then independently on a new simpler item
**Then** the assisted success keeps her at the simpler level and the independent success returns her to a fresh original-difficulty problem
**And** the transition works in the current session even when persistent misconception history is disabled.

_References — FR30–31, FR33 · DR26 · NFR18, NFR22, NFR24 · UX-DR8, 90, 112, 119, 130 · ED08_

## Tasks / Subtasks

- [x] Check a single error, replay, correction, intervening success, translation, assisted errors, unrelated work, easier assisted success and independent recovery.
- [x] Track distinct comparable independent errors per objective and difficulty. Step down after two and return only after independent success on the simpler item. Use in-session results under optional history restrictions.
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

Two distinct, unassisted first errors at the same difficulty lead to a smaller equal-strip task. Independent success resets the sequence, including after English translation alone. Assisted success on a simpler task keeps the simpler level. Independent success returns to a new standard item. The same rules work without optional history. Recommended practice reopens an outstanding adjustment instead of creating a second opportunity.

### File List

- `deeptutor/school_learning/application/lessons.py`
- `deeptutor/school_learning/storage/lessons.py`
- `deeptutor/school_learning/lessons/coaching.py`
- `deeptutor/school_learning/contracts/lessons.py`
- `deeptutor/school_learning/lessons/__init__.py`
- `deeptutor/school_learning/lessons/mathematics.py`
- `deeptutor/school_learning/storage/migrations/005_coaching.sql`
- `web/features/school-learning/lessons/messages.ts`
- `web/features/school-learning/lessons/ExerciseForm.tsx`
- `web/features/school-learning/lessons/LessonFeedback.tsx`
- `web/features/school-learning/lessons/StartLesson.tsx`
- `tests/school_learning/integration/test_lesson_coaching.py`
- `tests/school_learning/integration/test_lesson_household.py`
- `tests/school_learning/integration/lesson_support.py`
- `web/tests/school-learning-exercise.spec.tsx`

## Review

Implementation, independent review and integration checks completed. See the integration results below.

## Remaining acceptance checks

- [ ] Check the appropriateness of the simpler tasks for the pilot learner and complete the authorised family trial.

## Change Log

- 2026-12-26 — Implemented and exercised Story 5.6 against the approved Grade 4 boundaries.

### Integration review · 2026-12-26

Independent review covered evidence boundaries, recovery and replay. A signed browser session verified correction, new practice and difficulty changes. The device and family checks remain open.

[Integration results](school-verification.md#epic-5) · [Open pilot checks](school-pilot-checks.md)
