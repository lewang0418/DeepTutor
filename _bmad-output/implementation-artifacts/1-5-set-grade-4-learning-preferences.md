# Story 1.5: Set Grade 4 learning preferences

Status: done

## Story

As Emma’s authorised parent,
I want to set her learning preferences,
So that her next session uses Finnish Grade 4 mathematics with optional English support.

## Acceptance Criteria

**Given** Alex can manage Emma’s educational profile
**When** he saves age 10, Grade 4, a fractions objective, Finnish as primary language, English translation enabled and a 15-minute daily preference
**Then** the effective profile for a new session returns those values after reload
**And** the sibling’s preferences and the workspace interface language remain unchanged.

**Given** an invalid age or missing required field
**When** Alex submits the form
**Then** the invalid fields are identified inline and announced to assistive technology
**And** valid entries remain available for correction while the previously saved settings stay active.

**Given** the general learner profile can be edited through the existing account interface
**When** a learner changes it or submits a direct school settings request
**Then** parent-controlled school values remain unchanged
**And** the server rejects unauthorised school writes without changing unrelated account behaviour.

_References — FR02, FR06 · NFR08–09, NFR25 · AR03–04, AR12 · UX-DR4, 26, 183–187, 191, 245–246_

## Tasks / Subtasks

- [x] Check required and invalid inputs, time permission, sibling isolation and reload. Keep learner writes forbidden.
- [x] Use a dedicated strict profile payload for age, Grade 4, Finnish mathematics, a learning objective, optional English and time. Keep parent-only preferences separate from the self-editable account profile.
- [x] Show accessible errors on the affected field and preserve valid values. Use saved preferences when a session begins.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Preferences extends the family pilot in Epic 1. Follow the previous [Story 1.4](1-4-control-access-to-an-existing-learner.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-15-set-grade-4-learning-preferences) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Stored the confirmed age, grade, objective, language choices and optional daily minutes separately from host settings. Profile and time rights are independent. Shared field errors identify invalid values and preserve valid entries.

### File List

- `deeptutor/school_learning/application/preferences.py`
- `deeptutor/school_learning/contracts/family.py`
- `deeptutor/school_learning/security/privacy.py`
- `deeptutor/api/routers/school_learning/controls.py`
- `web/features/school-learning/parent/Preferences.tsx`
- `web/features/school-learning/parent/Profile.tsx`
- `tests/school_learning/test_controls.py`
- `tests/school_learning/test_student_data.py`
- `web/features/school-learning/parent/messages.ts`
- `web/i18n/init.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `deeptutor/api/router_index.json`
- `web/contracts/schema/openapi.json`
- `web/contracts/generated/api.ts`
- `docs/tests/docs_surface.json`

## Senior Developer Review (AI)

Exercised Grade 4, Finnish with optional English, the 15-minute preference, invalid values, one-right-only access and learner denial. A signed parent corrected the age and reopened the effective profile. The workspace language stayed unchanged.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
