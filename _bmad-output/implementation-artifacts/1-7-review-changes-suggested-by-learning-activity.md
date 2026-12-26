# Story 1.7: Review changes suggested by learning activity

Status: done

## Story

As Emma’s parent,
I want to approve lasting preferences while allowing permitted progress updates,
So that one request for help does not permanently change how Emma learns.

## Acceptance Criteria

**Given** automatic progress recording is permitted
**When** the same synthetic progress event arrives twice
**Then** the authorised update is recorded once
**And** disabled categories remain untouched.

**Given** Emma asks for a diagram once
**When** the preference policy evaluates that request
**Then** the current session may use a diagram immediately and Alex can review the proposed lasting change
**And** both rejection and no response leave the next session’s saved preference unchanged.

**Given** a pending preference proposal
**When** an authorised parent approves it
**Then** the next session uses the approved preference
**And** attempts to infer a diagnosis or automatically change age, permissions or provider controls produce no saved change.

_References — FR02, FR05 · NFR13, NFR22 · DR02, DR23 · AR04 · UX-DR26–27, 73, 125, 193_

## Tasks / Subtasks

- [x] Replay an event. Exercise rejection, unanswered and accepted proposals, including disabled settings.
- [x] Use an explicit diagram preference proposal with a reviewed status. Deduplicate permitted progress events and prevent arbitrary automatic profile edits.
- [x] Display pending suggestions in the parent profile, with approve and decline. Keep immediate help separate from the saved preference.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Suggestions extends the family pilot in Epic 1. Follow the previous [Story 1.6](1-6-choose-what-information-is-collected-and-retained.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-17-review-changes-suggested-by-learning-activity) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

A diagram request creates a single pending suggestion if allowed. Only an authorised parent can turn it into an ongoing preference. Nonresponses and rejection leave the stored choice intact. The optional event writer rejects unknown categories.

### File List

- `deeptutor/school_learning/security/privacy.py`
- `deeptutor/school_learning/application/preferences.py`
- `deeptutor/api/routers/school_learning/controls.py`
- `web/features/school-learning/parent/Preferences.tsx`
- `tests/school_learning/test_controls.py`
- `web/features/school-learning/parent/messages.ts`
- `web/i18n/init.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `deeptutor/api/router_index.json`
- `web/contracts/schema/openapi.json`
- `web/contracts/generated/api.ts`
- `docs/tests/docs_surface.json`

## Senior Developer Review (AI)

Checked duplicates, omitted and explicit decisions, a disabled category, an expired event and a rejected diagnostic field.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
