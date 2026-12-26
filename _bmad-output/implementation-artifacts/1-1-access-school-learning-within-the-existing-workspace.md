# Story 1.1: Access School Learning within the existing workspace

Status: done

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

- [x] Record the starting point (AC4).
  - [x] Use commit 68ff97771, an isolated DeepTutor home and synthetic identities. Capture the enabled modules, retained fixture checksums, environment and named failures before edits. Keep actual user settings and services untouched.
  - [x] Run the same CLI, SDK, WebSocket, module and workspace checks on the candidate. Record unavailable checks as pending.
- [x] Establish module ownership and access (AC1, AC3, AC4).
  - [x] Model the schema v1 manifest on the existing module manifests. Use ID `school-learning` and distribution `deeptutor-school-learning`. Own only `deeptutor/school_learning` and `deeptutor/api/routers/school_learning`. Keep web assets with the existing web distribution.
  - [x] Require server, knowledge, parsing, questions and mastery. Resolve reading, books, visualize and providers lazily. Test the landing page without a configured model. Avoid importing optional code into core at startup.
  - [x] Register the authenticated school router through the existing module path. Implement only the empty learner response for `GET /api/school/me/today`. Derive the learner from the current verified session. Accept no client-selected identity. Return no assignment or sibling data.
  - [x] Check module availability, enabled host authentication, authenticated identity and learner eligibility on every request. Review the learner route restrictions in `deeptutor/api/routers/auth.py`. Keep any allowlist change specific to this operation. Use existing denial responses and prevent caching of private responses.
- [x] Integrate the learner landing page (AC1–3).
  - [x] Resolve `/school` to `/school/today` for eligible learners. Keep pages thin under `web/app/(workspace)/school/`. Place the view and typed adapter under `web/features/school-learning/`. Reuse the generated client, authentication and workspace providers.
  - [x] Reuse AppShell, WorkspaceSidebar and LayoutPageBar. Gate the link on explicit school availability and eligibility. Cover direct URLs, loading, failure, disabled state and stale session transitions. Never flash protected content or display an empty assignment list for an access failure.
  - [x] Use existing localisation and semantic tokens. Suggested Finnish empty state “Tänään” and “Sinulla ei ole vielä tehtäviä.” Provide the English equivalent through the same translation system. Avoid dead actions, model controls and additional navigation shells.
- [x] Demonstrate compatibility (AC1–4).
  - [x] Add positive and negative API tests, navigation tests and a browser journey. Confirm that disabling the module removes access after the supported restart, preserves fixture contents and allows re-enabling without duplicate registration.
  - [x] Verify source and built wheel ownership and compare baseline results. Capture the command, outcome and reason for each skip. Include accessibility and layout evidence in the implementation record.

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

Codex (GPT-6)

### Debug Log References

- Compared the source at `68ff97771` with the feature branch using isolated DeepTutor homes and synthetic users. Python 3.11.14, FastAPI 0.168.4, Pydantic 2.14.4, Node 22.22.2 and Next 16.4.5. All 25 baseline modules enabled. Optional parser-docling, parser-liteparse, parser-markitdown and renderer-manim were unready. No baseline test failures.
- `uv run --no-sync python -m pytest -q tests deeptutor/learning/tests` covered CLI, SDK, WebSocket, modules and host regressions. Baseline 16,686 passed, candidate 16,691 passed. Both had 136 skips and 31 passing subtests. Regenerated the documentation surface after its snapshot check failed and reran the suite successfully.
- `npm --prefix web run check:fast` passed contracts, architecture, types, 1,538 Node tests, 1,926 Vitest tests (baseline 1,923), lint and localisation. Both runs reported 59 lint warnings. The school namespace has a dedicated bilingual key test.
- `uv run --no-sync lint-imports`, `python scripts/check_architecture.py`, `python scripts/sync_module_requirements.py --check` and `python scripts/export_frontend_contracts.py --check` passed in the project environment. Ruff and mypy with `--follow-imports=skip` passed on the school Python packages and their test.
- `scripts/build_modules.py` built 27 wheels offline. Checked ownership and exercised authenticated API requests from source and isolated unpacked wheels through enable, disable and re-enable with restarts. Learner 200, standard 403, anonymous 401, all 404 while disabled. Synthetic account bytes and retained fixture SHA-1 `a239aa150342239ecbd2f0df3a7c2d1e7c0d355a` unchanged.
- From web, `npx playwright test school-learning.audit.ts --project ui-audit --workers=2` passed 8 scenarios using cached Chromium and mocked API responses. Verified Classic and Modern, light and dark, 390/820/1440px, portrait and landscape, 100% and 200% root text, keyboard focus, 44px targets, sign-out races and access denial. Additional touch and live theme checks passed. Today text contrast measured 12.52:1 to 17.62:1.

#### Python skips

Replayed the skipped cases with pytest `-rs`. Counts by reported reason follow.

- 26 × requires the optional rag-lightrag extra
- 23 × Build the experimental TypeScript engine first
- 23 × fastapi-guard is an optional extra (deeptutor[guard])
- 16 × requires Node and the Remotion npm runtime
- 14 × could not import 'graphrag': No module named 'graphrag'
- 10 × DEEPTUTOR_TEST_REDIS_URL is not configured
- 3 × manim not installed
- 1 × could not import 'lightrag.utils': No module named 'lightrag'
- 1 × ffmpeg is needed to verify MP3 remuxing
- 1 × IUTF8 is not available
- 1 × Windows desktop control pipe
- 1 × explicit real API opt-in required
- 1 × requires a PocketBase 0.22 binary
- 1 × Windows venv console inheritance
- 1 × the /proc fallback only applies to Linux
- 1 × requires cmd.exe
- 1 × launches a real Windows .cmd shim
- 1 × could not import 'docling_core.types.doc': No module named 'docling_core'
- 1 × could not import 'nio': No module named 'nio'
- 1 × pandas is required for this regression test
- 1 × pyarrow is required for this regression test
- 1 × could not import 'pandas': No module named 'pandas'
- 1 × optional LightRAG SDK
- 1 × could not import 'lightrag': No module named 'lightrag'
- 1 × sentence_transformers is not installed
- 1 × RAG pipeline integration test skipped (set RAG_INTEGRATION_TESTS=1 to enable).
- 1 × Windows home and temp resolution
- 1 × optional parity test: no verified local cl100k_base fixture (set DEEPTUTOR_CL100K_FIXTURE to provide one)

### Completion Notes List

- Registered the optional school module and verified the current learner on the server before exposing an empty Today response. No model, migration or new external dependency is required.
- Integrated School Learning into the existing workspace. The page defaults to Finnish with an English toggle and keeps loading and denied states separate from the empty assignment view.
- Regenerated packaging, router and API artifacts. The contract generator also emitted upload media metadata on existing fields.
- Browser tests use fixtures. Backend checks used synthetic accounts separately. Assignment creation and exercises remain outside Story 1.1.
- Review fixes preserve focus during module refresh, synchronize retries across workspace consumers and apply the 44px minimum to school navigation. The restart test now counts actual GET route matches without expanding unrelated OpenAPI schemas.

### File List

- `_bmad-output/implementation-artifacts/1-1-access-school-learning-within-the-existing-workspace.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `deeptutor/api/router_index.json`
- `deeptutor/api/routers/school_learning/__init__.py`
- `deeptutor/modules/manifests/school-learning.json`
- `deeptutor/school_learning/__init__.py`
- `docs/tests/docs_surface.json`
- `pyproject.toml`
- `requirements/full.txt`
- `requirements/modules/school-learning.txt`
- `tests/modules/test_school_learning.py`
- `web/app/(workspace)/layout.tsx`
- `web/app/(workspace)/school/page.tsx`
- `web/app/(workspace)/school/today/page.tsx`
- `web/app/globals.css`
- `web/components/layout/AppShell.tsx`
- `web/components/sidebar/PageBar.tsx`
- `web/components/sidebar/SidebarNav.tsx`
- `web/components/sidebar/SidebarShell.tsx`
- `web/components/sidebar/page-sections.ts`
- `web/contracts/generated/api.ts`
- `web/contracts/schema/openapi.json`
- `web/features/school-learning/SchoolAccess.tsx`
- `web/features/school-learning/SchoolLink.tsx`
- `web/features/school-learning/Today.tsx`
- `web/features/school-learning/access.ts`
- `web/features/ui-layout/modern/modern.css`
- `web/hooks/useModules.ts`
- `web/i18n/init.ts`
- `web/lib/auth.ts`
- `web/lib/navigation.ts`
- `web/tests/e2e/school-learning.audit.ts`
- `web/tests/school-learning.spec.ts`

## Senior Developer Review (AI)

2026-12-26 · Approved after fixes on `feat/1-1-school-workspace`. All four acceptance criteria met for the empty Today slice. File list reconciled with Git. No new dependencies or storage changes.

- **H1 and M2** — SchoolAccess uses the inventory's focus refresh. The language control stays mounted and one Today request runs per refresh. Account changes still invalidate the view and cancel prior requests.
- **H2** — Scoped minimum target sizes to school routes, including inherited controls. Checked both layouts and themes at 390, 820 and 1440px with 100% and 200% root text.
- **M1** — Retrying module discovery updates all mounted consumers. Simulated an initial 503 and verified both Today and its sidebar link recovered.
- **M3** — The restart test passed in a new DeepTutor home without main.yaml. It verifies zero route owners while disabled and exactly one after enabling.

Verification after review: 119 Python module, authentication and packaging tests passed, including a separate clean-home rerun of the four school tests. Scoped Ruff and mypy passed. Web check:fast passed with 1,538 Node tests and 1,926 Vitest tests. All nine Chromium scenarios passed using mocked APIs. Full Python suite results above predate the review fixes. Browser checks used the installed cached Chromium build.

## Change Log

- 2026-12-26 — Implemented and verified Story 1.1 on `feat/1-1-school-workspace`. Submitted for review.
- 2026-12-26 — Resolved two high and three medium review findings, verified regression coverage and marked Story 1.1 done.
