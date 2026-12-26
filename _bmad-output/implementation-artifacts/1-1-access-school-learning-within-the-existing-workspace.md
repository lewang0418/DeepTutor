# Story 1.1: Access School Learning within the existing workspace

Status: ready-for-dev

## Story

As a student with a DeepTutor learner account,
I want to open School Learning from the workspace,
So that I can start in a familiar environment.

## Acceptance Criteria

### AC1 · Eligible learner opens Today

**Given** a recorded synthetic baseline and an enabled school module
**When** a learner opens School Learning from the sidebar
**Then** /school opens Today with an age-appropriate empty state
**And** it shows no AI prompt, model selector or provider configuration.

### AC2 · Accessible workspace layouts

**Given** either workspace layout
**When** the learner switches themes and uses the landing page at 390, 820 and 1440px
**Then** the inherited navigation, page bar behaviour and typography remain consistent
**And** keyboard focus, 200% text enlargement and student targets of at least 44 × 44px remain usable.

### AC3 · Deny unauthenticated access

**Given** a signed-out visitor or a host with authentication disabled
**When** a protected school page or resource is requested
**Then** the visitor receives no protected content
**And** unrelated DeepTutor authentication behaviour remains unchanged.

### AC4 · Module isolation and compatibility

**Given** the proposed school manifest and a synthetic retained-data fixture
**When** source and wheel ownership checks run and the module is disabled
**Then** no duplicate paths exist and school navigation and protected operations become unavailable
**And** retained data is unchanged and the baseline CLI, SDK, WebSocket and workspace checks show zero new failures.

_References — FR06 · NFR08–09, NFR25–26, NFR29–30 · AR01–03, AR12, AR14 · UX-DR1–3, 11–25, 192–194, 199, 223–236 (landing page)_

## Tasks / Subtasks

- [ ] Record the starting point (AC4).
  - [ ] Use commit 68ff97771, an isolated DeepTutor home and synthetic identities. Capture the enabled modules, retained fixture checksums, environment and named failures before edits. Keep actual user settings and services untouched.
  - [ ] Run the same CLI, SDK, WebSocket, module and workspace checks on the candidate. Record unavailable checks as pending.
- [ ] Establish module ownership and access (AC1, AC3, AC4).
  - [ ] Model the schema v1 manifest on the existing module manifests. Use ID `school-learning` and distribution `deeptutor-school-learning`. Own only `deeptutor/school_learning` and `deeptutor/api/routers/school_learning`. Keep web assets with the existing web distribution.
  - [ ] Require server, knowledge, parsing, questions and mastery. Resolve reading, books, visualize and providers lazily. Test the landing page without a configured model. Avoid importing optional code into core at startup.
  - [ ] Register the authenticated school router through the existing module path. Implement only the empty learner response for `GET /api/school/me/today`. Derive the learner from the current verified session. Accept no client-selected identity. Return no assignment or sibling data.
  - [ ] Check module availability, enabled host authentication, authenticated identity and learner eligibility on every request. Review the learner route restrictions in `deeptutor/api/routers/auth.py`. Keep any allowlist change specific to this operation. Use existing denial responses and prevent caching of private responses.
- [ ] Integrate the learner landing page (AC1–3).
  - [ ] Resolve `/school` to `/school/today` for eligible learners. Keep pages thin under `web/app/(workspace)/school/`. Place the view and typed adapter under `web/features/school-learning/`. Reuse the generated client, authentication and workspace providers.
  - [ ] Reuse AppShell, WorkspaceSidebar and LayoutPageBar. Gate the link on explicit school availability and eligibility. Cover direct URLs, loading, failure, disabled state and stale session transitions. Never flash protected content or display an empty assignment list for an access failure.
  - [ ] Use existing localisation and semantic tokens. Suggested Finnish empty state “Tänään” and “Sinulla ei ole vielä tehtäviä.” Provide the English equivalent through the same translation system. Avoid dead actions, model controls and additional navigation shells.
- [ ] Demonstrate compatibility (AC1–4).
  - [ ] Add positive and negative API tests, navigation tests and a browser journey. Confirm that disabling the module removes access after the supported restart, preserves fixture contents and allows re-enabling without duplicate registration.
  - [ ] Verify source and built wheel ownership and compare baseline results. Capture the command, outcome and reason for each skip. Include accessibility and layout evidence in the implementation record.

## Dev Notes

Story 1.1 is the first vertical slice of Epic 1. It has no story prerequisites. Use an existing synthetic learner. Story 1.2 adds parent authority, 1.3–1.4 create profiles and links, 1.5–1.9 handle settings and data controls, and 1.10–1.11 cover account switching and recovery. Do not build these flows, assignment storage, exercises or a tutoring capability here. No new dependency or migration is planned.

### Project Structure Notes

- Check `deeptutor/modules/catalog.py`, `deeptutor/modules/manifests/mastery.json` and the module builder before introducing the new manifest. Follow AV01. Shared CLI, SDK and WebSocket behaviour must survive a missing school module.
- Inspect `web/app/(workspace)/layout.tsx`, `web/components/sidebar/nav-entries.ts`, `web/hooks/useAuthStatus.ts` and `web/tests/learner-navigation.spec.tsx`. Ordinary accounts without a learning policy can see normal navigation by default. That fallback cannot grant school access. Preserve existing navigation order and learner restrictions.
- Use the repository toolchain and lockfiles. The planning baseline uses Python 3.11, FastAPI, Pydantic 2, Node 22, Next.js 16 App Router and React 19. Confirm installed versions locally. Keep the existing deployment and one shared workspace shell. Regenerate affected router indexes and client contracts with the repository scripts.
- Measure usable content width after sidebar and gutters. Stack below 520px, allow two columns from 520px and existing grids from 800px. Keep the empty state simple. Collapse navigation on narrow screens.

### Verification plan

| Case | Expected evidence |
|---|---|
| Authenticated learner, enabled module | Sidebar and direct navigation both reach the same Today view. Reload works with no model or provider. |
| Anonymous, expired session, non-learner or authentication disabled | No protected response on either page or the API. No school navigation. Unrelated host routes retain baseline behaviour. |
| Disabled or absent module | No link, protected data or import error. Repeat on source and isolated wheel installations. Verify fixture hashes after re-enable. |
| Classic and Modern, light and dark | Check all three AC2 widths, portrait and landscape, keyboard focus, 200% text, 44px targets, normal contrast ≥4.5:1 and large text ≥3:1. |

Start with the following checks and extend them with the new tests and applicable baseline suites from the PRD.

```sh
uv run --no-sync python -m pytest -q tests/modules/test_modules.py tests/modules/test_source_distribution.py
uv run --no-sync python scripts/check_architecture.py
uv run --no-sync python scripts/sync_module_requirements.py --check
uv run --no-sync python scripts/export_frontend_contracts.py --check
npm --prefix web run architecture:check
npm --prefix web run contracts:check
npm --prefix web run check:fast
```

### References

- [Epic 1 and approved scenarios](../planning-artifacts/epics.md#story-11-access-school-learning-within-the-existing-workspace)
- [Authentication and security](../planning-artifacts/architecture.md#authentication--security), [frontend architecture](../planning-artifacts/architecture.md#frontend-architecture) and AV01 in the same document.
- [UX requirements](../planning-artifacts/epics.md#ux-design-requirements) and [workspace design](../planning-artifacts/ux-design-specification.md).
- [PRD compatibility checks](../planning-artifacts/prd.md#compatibility-checks-for-release-candidates), [project context](../project-context.md), [module packaging](../../docs-for-dev/MODULES.md) and [test guide](../../docs-for-dev/TESTING.md).
- Framework guidance for [Next.js access checks](https://nextjs.org/docs/app/guides/authentication) and [FastAPI route dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-in-path-operation-decorators/).

## Dev Agent Record

### Agent Model Used

Codex prepared the story. Record the implementation model during development.

### Debug Log References

No implementation runs yet.

### Completion Notes List

Story preparation complete. All four acceptance scenarios are mapped to tasks. Implementation and runtime verification remain open.

### File List

No application files changed during preparation.
