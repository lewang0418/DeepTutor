# Story 1.6: Choose what information is collected and retained

Status: done

## Story

As a linked parent with retention permission,
I want to configure collection categories and retention for each child,
So that the school workspace keeps only permitted information.

## Acceptance Criteria

**Given** Emma’s parental controls show required and optional information separately
**When** Alex disables an optional category and saves a retention period
**Then** the settings persist after reload and apply only to Emma
**And** Emma can read a short age-appropriate explanation of what is recorded and shared.

**Given** the category is disabled
**When** a synthetic learning event includes a value in that category
**Then** no new value from it reaches storage, personalisation or an outgoing provider payload
**And** permitted categories continue to work.

**Given** a controlled clock and records on either side of the expiry boundary
**When** retention cleanup runs twice
**Then** expired values disappear from active records and derived inputs
**And** unexpired values and the sibling’s records remain unchanged.

_References — FR04, FR06 · NFR08, NFR10, NFR13 · DR02, DR07 · AR04 · UX-DR27, 73, 125, 184–185, 191_

## Tasks / Subtasks

- [x] Use a controlled UTC clock, a sibling and events on both sides of the cutoff. Verify a disabled category leaves no new value.
- [x] Separate required school records from optional progress and reasoning. Enforce permitted categories at the write boundary, filter derived inputs and implement idempotent time-based cleanup.
- [x] Present collection and retention choices by child, and Finnish learner-readable text about storage and sharing.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Retention extends the family pilot in Epic 1. Follow the previous [Story 1.5](1-5-set-grade-4-learning-preferences.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-16-choose-what-information-is-collected-and-retained) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Separated necessary continuity records from optional progress, written reasoning and proposals. Storage applies the category policy and the expiry cutoff. The existing background leader runs a bounded maintenance pass at startup and every 15 minutes. A child can open the short privacy explanation in Today.

### File List

- `deeptutor/school_learning/security/privacy.py`
- `deeptutor/school_learning/maintenance.py`
- `deeptutor/school_learning/application/preferences.py`
- `deeptutor/api/routers/school_learning/controls.py`
- `web/features/school-learning/parent/Privacy.tsx`
- `web/features/school-learning/student/PrivacyNotice.tsx`
- `web/features/school-learning/Today.tsx`
- `deeptutor/modules/manifests/school-learning.json`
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

Verified the cutoff on both sides, a repeated pass, separate sibling settings, disabled categories and the live Finnish notice. A paired service callback test caught and corrected the startup and shutdown naming convention.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
