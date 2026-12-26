# Story 1.10: Switch accounts safely on a shared device

Status: done

## Story

As a family member using a shared tablet,
I want each account to open only its own authorised environment,
So that another person cannot see the previous user’s information.

## Acceptance Criteria

**Given** a parent has opened a protected child profile
**When** the device switches to a learner and the learner uses Back, refresh or a copied parent URL
**Then** the parent’s data and controls remain inaccessible, including during loading
**And** the learner reaches their own permitted view.

**Given** two siblings and an in-flight response for the first
**When** the second signs in before that response arrives
**Then** late responses and previous subscriptions cannot populate the second account’s view
**And** protected state is cleared on account or workspace change without sensitive records remaining in persistent browser storage.

**Given** an expired session or a signed-out visitor
**When** a private route is reopened
**Then** authenticated access is required and protected data is withheld
**And** anonymous crawlers receive an access denial or indexing exclusion for each private route.

_References — FR06 · NFR08–09, NFR14 · WA33–35 · AR03, AR12 · UX-DR193–195, 198, 262_

## Tasks / Subtasks

- [x] Exercise late responses, sign-out, copied URLs, direct routes, browser Back and expired authentication. Verify no private payload in persistent browser storage.
- [x] Scope transient state to the active principal and workspace. Abort pending loads when the principal changes and invalidate history restores. Apply noindex and private response headers.
- [x] Reset the school subtree on identity transitions. Display only the authorised view and give signed-out users the existing sign-in path.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Shared devices extends the family pilot in Epic 1. Follow the previous [Story 1.9](1-9-inspect-correct-and-delete-school-information.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-110-switch-accounts-safely-on-a-shared-device) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Added principal checks, same-tab and cross-tab invalidation, history-cache protection, hidden-tab revalidation and cancellation of obsolete loads. School pages carry noindex and school responses are private and non-cacheable.

### File List

- `deeptutor/api/routers/school_learning/__init__.py`
- `deeptutor/api/routers/school_learning/dependencies.py`
- `web/features/school-learning/SchoolAccess.tsx`
- `web/features/school-learning/SchoolWorkspace.tsx`
- `web/features/school-learning/access.ts`
- `web/lib/auth.ts`
- `web/app/(workspace)/school/layout.tsx`
- `web/app/(workspace)/school/today/page.tsx`
- `tests/modules/test_school_learning.py`
- `tests/school_learning/test_authority.py`
- `web/features/school-learning/parent/messages.ts`
- `web/i18n/init.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `deeptutor/api/router_index.json`
- `web/contracts/schema/openapi.json`
- `web/contracts/generated/api.ts`
- `docs/tests/docs_surface.json`

## Senior Developer Review (AI)

Fixed stale cached identity after a switch with browser storage unavailable. Tested an in-flight sign-out, a cached document, protected storage, a copied parent URL, expired authentication, refresh and a live parent-to-learner switch. Repeated focus preserves the current control when the account remains the same.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
