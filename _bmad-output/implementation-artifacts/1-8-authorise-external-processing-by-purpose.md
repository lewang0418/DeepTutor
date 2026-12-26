# Story 1.8: Authorise external processing by purpose

Status: done

## Story

As a linked parent with processing permission,
I want to see what leaves the household server and enable specific purposes,
So that I can control external use of Emma’s information.

## Acceptance Criteria

**Given** a configured provider and no prior permission
**When** Alex opens the processing controls
**Then** he sees the provider, purpose, data categories, retention period or unknown status and deletion options
**And** recognition, embeddings, exercise generation, evaluation, tutoring and translation default to disabled for student content.

**Given** only translation is enabled for Emma
**When** synthetic requests for all six purposes pass through the dispatch policy
**Then** only the translation stub receives the minimum permitted excerpt
**And** no sibling records, unrelated pages, personal identifiers or provider credentials appear in browser responses or diagnostic logs.

**Given** an enabled task with queued work and a pending retry
**When** permission is revoked before dispatch
**Then** neither request leaves the server and an unconfigured provider also receives zero requests
**And** non-local transfers of student information require encrypted transport.

_References — FR04, FR06 · NFR09–12 · DR05–06 · AR05 · AS12–16 · UX-DR27, 73, 184–185, 191_

## Tasks / Subtasks

- [x] Exercise minimum synthetic payloads, unconfigured endpoints, cancelled retries and reauthorisation for every purpose.
- [x] Bind six independent opt-ins to the configured endpoint and purpose. Enforce encrypted non-local transport. Resolve permissions immediately before dispatch, fail closed on provider changes and exclude private fields.
- [x] Explain each purpose, provider, categories, retention and deletion options before saving, with a default of no external sharing.
- [x] Run affected regression checks, review permissions and document verification and any pilot limitations.

## Dev Notes

Processing extends the family pilot in Epic 1. Follow the previous [Story 1.7](1-7-review-changes-suggested-by-learning-activity.md) and the existing authenticated workspace on the fork’s dev branch. Keep AppShell, keyboard focus and the 44px student target minimum from b7b3c08a5. Use synthetic identities, temporary homes and stubbed providers. No production data or changes to account schemas.

### Project Structure Notes

Keep domain decisions in `deeptutor/school_learning/`, adapters in `deeptutor/api/routers/school_learning/`, thin pages under `web/app/(workspace)/school/` and views in `web/features/school-learning/`. Use the host identity and guardian stores, server-side checks and short transactions on the dedicated SQLite database. Use the existing Python 3.11, Pydantic 2, FastAPI, Next 16, React 19 and i18next toolchain. Test via pytest, Vitest and applicable Chromium journeys in both layouts. Rebuild router indexes and generated contracts when REST changes.

### References

- [Story and source requirements](../planning-artifacts/epics.md#story-18-authorise-external-processing-by-purpose) and [privacy controls](../planning-artifacts/prd.md#privacy-and-parental-control)
- [Architecture and decisions AV01–16](../planning-artifacts/architecture.md#validation-issues-addressed), [workspace UX](../planning-artifacts/ux-design-specification.md), [project conventions](../project-context.md)
- [SQLite journaling](https://sqlite.org/wal.html), [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Next authentication](https://nextjs.org/docs/app/guides/authentication)

## Dev Agent Record

### Agent Model Used

Codex (GPT-6)

### Debug Log References

- The isolated family suite passed 51 tests with real local identities and synthetic records. The Chromium suite passed 15 scenarios using fixture responses. Additional signed browser checks exercised the API through Next.
- See the [integration evidence](school-verification.md#epic-1) for project checks and known limits.

### Completion Notes List

Kept all six purposes off by default. Each approval binds to a child, guardian relationship, purpose, endpoint and model. Removing a guardian permission discards the associated approval. The page labels provider retention and deletion limits.

### File List

- `deeptutor/school_learning/security/providers.py`
- `deeptutor/school_learning/contracts/family.py`
- `deeptutor/school_learning/application/enrollment.py`
- `deeptutor/api/routers/school_learning/controls.py`
- `deeptutor/api/routers/school_learning/dependencies.py`
- `web/proxy.ts`
- `web/features/school-learning/parent/Privacy.tsx`
- `tests/school_learning/test_controls.py`
- `web/features/school-learning/parent/messages.ts`
- `web/i18n/init.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `deeptutor/api/router_index.json`
- `web/contracts/schema/openapi.json`
- `web/contracts/generated/api.ts`
- `docs/tests/docs_surface.json`

## Senior Developer Review (AI)

Reviewed transport, response and logging boundaries. Synthetic requests covering six purposes allowed only the selected excerpt to the translation stub. Retrying after withdrawal, losing and regaining authority, incomplete configuration and insecure origins were denied. No external provider was used.

## Change Log

- 2026-12-26 — Prepared, implemented and reviewed the family pilot changes.
