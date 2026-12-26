# Story 1.11: Recover family records without restoring revoked access

Status: done

## Story

As a household administrator,
I want to verify a family backup before reopening School Learning,
So that recovery preserves valid profiles and respects later privacy decisions.

## Acceptance Criteria

**Given** a disposable installation with two learners, linked guardians and synthetic existing workspace data
**When** writers are stopped and a coordinated encrypted backup is restored offline
**Then** identity links, school records, assets, runtime data and each external workspace including hidden state match the backup inventory
**And** provider dispatch stays disabled during verification.

**Given** a backup predating a child-data deletion and a guardian revocation
**When** the restore check applies independently retained deletion and revocation markers and current expiry rules
**Then** removed information and revoked access remain unavailable after restart
**And** if marker currency cannot be established, affected records remain quarantined and no related job is dispatched.

**Given** an isolated pre-upgrade copy
**When** the school schema changes introduced so far are applied, restarted twice and rolled back using the verified backup
**Then** identifiers, ownership, relationships and checksums match the applicable expected state, accounting for documented changes and current privacy restrictions
**And** verification reports zero missing, duplicated, reassigned or unreadable retained records. A failed verification keeps affected data offline.

_References — FR03–04, FR06 · NFR08, NFR13, NFR21, NFR29–30 · AR06, AR13–14 · BK01–10, architecture AV12 · UX-DR73, 262 (privacy after recovery)_

## Tasks / Subtasks

- [x] Use two synthetic learners, protected assets and hidden workspace files. Check tamper, missing history, later deletion, revoked link and migration rollback.
- [x] Provide offline coordinated encrypted backup and verification of runtime data and all external workspaces. Reconcile current independent markers before enabling restored access. Keep uncertain restores offline.
- [x] Provide operator instructions and verification results without child content. Do not start providers or run a real restore.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Recovery extends the family pilot in Epic 1. Follow the previous [Story 1.10](1-10-switch-accounts-safely-on-a-shared-device.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-111-recover-family-records-without-restoring-revoked-access) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Added an offline encrypted inventory and restore command with explicit external workspace selection and a separately held policy receipt. The verified candidate uses a new home, rebased workspace registrations and current restrictions. Upgrade checks preserve each existing row. A failed candidate stays in quarantine.

### File List

- `deeptutor/school_learning/storage/database.py`
- `deeptutor/school_learning/storage/migrations/001_family.sql`
- `deeptutor/school_learning/recovery/__init__.py`
- `deeptutor/school_learning/recovery/__main__.py`
- `deeptutor/school_learning/recovery/archive.py`
- `deeptutor/school_learning/recovery/inventory.py`
- `deeptutor/school_learning/recovery/policy.py`
- `tests/school_learning/test_recovery.py`
- `tests/school_learning/test_school_storage.py`
- `scripts/build_modules.py`
- `MANIFEST.in`
- `docs-for-dev/SCHOOL_LEARNING.md`
- `docs-for-dev/README.md`
- `README.md`

## Senior Developer Review (AI)

Exercised a pre-school installation, hidden state and multiple workspaces, corruption, stale receipt, prior revocation, expired history, deletion, two reopens and rollback. A local command rehearsal verified 99 files, 10 registrations, two learner profiles and two links. The operator must independently establish the most recent policy receipt. No live upgrade was run.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
