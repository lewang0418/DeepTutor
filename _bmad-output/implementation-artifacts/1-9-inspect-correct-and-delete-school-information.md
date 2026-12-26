# Story 1.9: Inspect, correct and delete school information

Status: done

## Story

As a linked parent with student data permission,
I want to review, correct and delete Emma’s school information,
So that inaccurate or removed information no longer shapes her learning.

## Acceptance Criteria

**Given** an authorised parent viewing Emma’s stored school data
**When** Alex corrects a permitted value and reloads
**Then** the view and effective personalisation inputs use the corrected value
**And** the sibling’s information is unchanged.

**Given** an identified deletion scope
**When** Alex cancels the confirmation dialog
**Then** no record is changed
**And** focus returns to the initiating control.

**Given** synthetic school records, a derived input and a protected attachment linked to Emma
**When** Alex confirms deletion and retries after an interrupted cleanup
**Then** selected data becomes inaccessible immediately and cleanup removes it from active stores, attachments and personalisation without affecting unrelated records
**And** a minimal deletion marker supports recovery without storing deleted content. The UI distinguishes confirmed local removal from any unconfirmed provider deletion.

_References — FR03–04, FR06 · NFR08–09, NFR13 · AR04–06 · architecture AV04, AV12 · UX-DR26, 73, 180, 190, 205, 248_

## Tasks / Subtasks

- [x] Test deletion and retry, attachment removal, sibling retention and confirmed versus unknown external deletion.
- [x] Authorise corrections separately. Remove the selected learner’s school data and derived records, persist a content-free marker and retry interrupted asset cleanup. Preserve the underlying host account.
- [x] Require confirmation in a named dialog with Escape and focus restoration. Distinguish cancellation and completed local erasure.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Lifecycle extends the family pilot in Epic 1. Follow the previous [Story 1.8](1-8-authorise-external-processing-by-purpose.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-19-inspect,-correct-and-delete-school-information) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Added the authorised history view and an age-only correction. Confirmed school removal clears dependent data and external approvals in the first transaction, preserves account links and collection controls, and retries file cleanup from a minimal opaque marker. A duplicate request cannot erase later work.

### File List

- `deeptutor/school_learning/application/student_data.py`
- `deeptutor/school_learning/security/__init__.py`
- `deeptutor/school_learning/storage/database.py`
- `deeptutor/api/routers/school_learning/controls.py`
- `web/features/school-learning/parent/StudentData.tsx`
- `web/features/school-learning/parent/Profile.tsx`
- `tests/school_learning/test_student_data.py`
- `web/features/school-learning/parent/messages.ts`
- `web/i18n/init.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `deeptutor/api/router_index.json`
- `web/contracts/schema/openapi.json`
- `web/contracts/generated/api.ts`
- `docs/tests/docs_surface.json`

## Senior Developer Review (AI)

Verified cancellation, Escape, focus restoration, provider caveat, sibling preservation, interruption and symlink confinement. The live test erased only a disposable child's school records.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
