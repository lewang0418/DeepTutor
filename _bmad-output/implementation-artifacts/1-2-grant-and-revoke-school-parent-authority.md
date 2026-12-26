# Story 1.2: Grant and revoke school parent authority

Status: done

## Story

As the household administrator,
I want to grant or revoke school parent authority for an eligible account,
So that I control who can use parent functions.

## Acceptance Criteria

**Given** a standard adult account without school authority
**When** the administrator grants parent authority and the adult opens /school
**Then** the adult sees the parent Overview with an empty child list
**And** the grant alone exposes no existing child or report.

**Given** an ordinary user, a learner and an administrator
**When** an ordinary user tries to grant authority or the administrator selects a learner as parent
**Then** the server rejects the change and leaves existing privileges intact
**And** administration alone never grants access to school learning records.

**Given** a parent with an open session
**When** the administrator revokes the role
**Then** the next protected operation is denied without requiring a new login
**And** the audit record identifies the actor, target, action and time without credentials or profile content.

_References — FR01, FR06 · NFR08–09, NFR11 · AR02–03 · AS01–07, AS16, AS19 · UX-DR3, 193, 195_

## Tasks / Subtasks

- [x] Grant, reject and revoke with the same token. Check no child appears through authority alone, including after reload.
- [x] Grant or withdraw school authority by existing stable user ID. Recheck identity, role, account state, module state and authority on every operation. Use a minimal audit event.
- [x] Build an administrator-only access panel and route authorised adults to My Children. Only confirmed learners can see Today.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Authority extends the family pilot in Epic 1. Follow the previous [Story 1.1](1-1-access-school-learning-within-the-existing-workspace.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-12-grant-and-revoke-school-parent-authority) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Parent status is an explicit grant on a current local adult ID. A grant opens an empty roster. Revocation removes school links and invalidates a parent's open view. The actor, target, operation and UTC time are the entire audit event apart from its opaque ID.

### File List

- `deeptutor/api/routers/school_learning/family.py`
- `deeptutor/api/routers/school_learning/dependencies.py`
- `deeptutor/school_learning/application/family.py`
- `deeptutor/school_learning/security/__init__.py`
- `deeptutor/school_learning/contracts/family.py`
- `deeptutor/school_learning/storage/migrations/001_family.sql`
- `deeptutor/school_learning/storage/database.py`
- `deeptutor/school_learning/errors.py`
- `web/features/school-learning/parent/AccessPanel.tsx`
- `web/features/school-learning/parent/Family.tsx`
- `web/features/school-learning/parent/Resource.tsx`
- `web/app/(workspace)/school/admin/page.tsx`
- `web/app/(workspace)/school/parent/page.tsx`
- `web/app/(workspace)/school/page.tsx`
- `web/features/school-learning/SchoolAccess.tsx`
- `web/features/school-learning/SchoolWorkspace.tsx`
- `web/features/school-learning/api.ts`
- `web/app/globals.css`
- `tests/school_learning/conftest.py`
- `tests/school_learning/test_authority.py`
- `web/features/school-learning/parent/messages.ts`
- `web/i18n/init.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `deeptutor/api/router_index.json`
- `web/contracts/schema/openapi.json`
- `web/contracts/generated/api.ts`
- `docs/tests/docs_surface.json`

## Senior Developer Review (AI)

Checked ordinary adults, a learner, admin, anonymous and disabled accounts. The admin can assign permissions but cannot read a child's record.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
