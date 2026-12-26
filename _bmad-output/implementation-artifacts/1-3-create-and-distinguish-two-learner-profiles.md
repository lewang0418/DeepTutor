# Story 1.3: Create and distinguish two learner profiles

Status: done

## Story

As an authorised parent,
I want to add each child to My Children,
So that their settings and learning records remain separate.

## Acceptance Criteria

**Given** Alex has parent authority and no linked children
**When** he creates Emma and a second learner using the existing account workflow
**Then** each learner has a distinct stable identity and a separate active creator link
**And** both appear after reload, without requesting identity documents or granting access to any pre-existing child.

**Given** two linked children and synthetic history entries scoped to each
**When** Alex selects each profile in turn
**Then** each view returns only that learner’s settings and history
**And** neither a sibling nor an unrelated parent can retrieve the other child's profile by ID.

**Given** a duplicate creation request or an interruption between account creation and linking
**When** creation is retried
**Then** a successful retry leaves one usable profile and one link for that request
**And** an unresolved partial record remains inaccessible and cannot claim an existing account.

_References — FR01, FR06 · NFR08–09, NFR22 · AR03, AR06 · architecture AV04 · UX-DR26, 70, 184, 186–187, 191_

## Tasks / Subtasks

- [x] Exercise concurrent retries, interrupted linking, a username collision, two learners and a sibling read. Verify that no password appears in responses or logs.
- [x] Reserve the request and learner ID before creating a learner with the existing identity store and learner grant. Create only with a new username, quarantine pending identities and bind the creator once.
- [x] Offer Add child and an individually addressed profile for each permitted child. Preserve form values on failure.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Provisioning extends the family pilot in Epic 1. Follow the previous [Story 1.2](1-2-grant-and-revoke-school-parent-authority.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-13-create-and-distinguish-two-learner-profiles) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Provisioning reserves a stable learner ID before creating a host account and its restricted grant. The existing identity writer checks that the name and ID remain unclaimed. Password activation uses a conditional update. A retried request or a reload under the same creator can finish an interrupted creation.

### File List

- `deeptutor/school_learning/application/enrollment.py`
- `deeptutor/api/routers/school_learning/family.py`
- `deeptutor/multi_user/identity.py`
- `web/features/school-learning/parent/NewChild.tsx`
- `web/features/school-learning/parent/Family.tsx`
- `web/features/school-learning/parent/Profile.tsx`
- `web/shared/ui/Dialog.tsx`
- `web/app/(workspace)/school/parent/students/[id]/page.tsx`
- `web/tests/integration/ui-primitives.spec.tsx`
- `tests/school_learning/test_family.py`
- `web/features/school-learning/parent/messages.ts`
- `web/i18n/init.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `deeptutor/api/router_index.json`
- `web/contracts/schema/openapi.json`
- `web/contracts/generated/api.ts`
- `docs/tests/docs_surface.json`

## Senior Developer Review (AI)

Addressed the independent review finding that a reload lost the original request token. Tested simultaneous retries, partial creation, another parent's attempt, a second child and a new key after reload. The shared dialog now respects a password field already focused on its first frame.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
