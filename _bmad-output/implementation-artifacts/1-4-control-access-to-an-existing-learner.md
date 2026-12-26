# Story 1.4: Control access to an existing learner

Status: done

## Story

As the household administrator,
I want to grant individual permissions for an existing child and revoke them independently,
So that each parent sees only the children and controls entrusted to them.

## Acceptance Criteria

**Given** two eligible parents and two learners
**When** the administrator links Alex to Emma with profile management only
**Then** the school policy allows the authorised profile operation only for Emma
**And** denies ungranted operations, including retention, provider consent and deletion, even when workspace membership is shared.

**Given** an active relationship
**When** a parent attempts to self-link or widen their own grant
**Then** the request fails and the permissions remain unchanged
**And** the policy tests exercise each existing guardian grant and GP01–GP05 with both permitted and denied cases.

**Given** two authorised links to Emma
**When** one is revoked while its parent has the profile open
**Then** subsequent reads, writes and protected event delivery through that link are denied, including reconnect and replay
**And** the other authorised link continues to work and the revocation is audited.

_References — FR01, FR06 · NFR08–09, NFR14 · AR03 · GP01–05, architecture AV02 · UX-DR3, 27, 193, 246_

## Tasks / Subtasks

- [x] Use a full allow/deny matrix and a live second parent. Verify access after guardian or parent revocation, on fresh requests and when replay is available.
- [x] Resolve each linked child by exact guardian relationship ID. Check both upstream permissions and school-only constraints per operation. An administrator may assign and revoke each right independently.
- [x] Show existing learner selection and permission controls to administrators. Filter each linked child’s actions to granted rights.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Permissions extends the family pilot in Epic 1. Follow the previous [Story 1.3](1-3-create-and-distinguish-two-learner-profiles.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-14-control-access-to-an-existing-learner) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Resolved the exact active guardian relationship and intersected its host rights with the school's decisions. Added an administrator editor for all nine permissions. Changes to host grants are recorded in the school database before the conditional host write. Maintenance reconciles unfinished grants.

### File List

- `deeptutor/school_learning/application/enrollment.py`
- `deeptutor/school_learning/security/__init__.py`
- `deeptutor/school_learning/storage/migrations/001_family.sql`
- `deeptutor/school_learning/maintenance.py`
- `deeptutor/api/routers/school_learning/family.py`
- `deeptutor/multi_user/guardians.py`
- `web/features/school-learning/parent/Links.tsx`
- `tests/school_learning/test_family.py`
- `web/features/school-learning/parent/messages.ts`
- `web/i18n/init.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `deeptutor/api/router_index.json`
- `web/contracts/schema/openapi.json`
- `web/contracts/generated/api.ts`
- `docs/tests/docs_surface.json`

## Senior Developer Review (AI)

Fixed potential loss of host permissions granted after the school link, and an interrupted grant leaving privilege without a school decision. Tests inject both store failures and check the nine-right matrix, two parents, two learners and a revoked relationship replaced by a new one. The family slice sends no private stream. Subsequent lesson and dashboard transports require their own reauthorisation checks.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
