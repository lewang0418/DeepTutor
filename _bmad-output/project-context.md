---
project_name: 'DeepTutor'
user_name: 'Leon'
date: '2026-12-25T13:15:00+02:00'
sections_completed:
  - technology_stack
  - language_rules
  - framework_rules
  - testing_rules
  - quality_rules
  - workflow_rules
  - anti_patterns
existing_patterns_found: 6
status: 'complete'
rule_count: 48
optimized_for_llm: true
---

# Project Context for AI Agents

Read before changing DeepTutor. This guide covers Leon's independent fork, its development
workflow and the implementation details most likely to cause regressions.

## Technology Stack & Versions

**DeepTutor 1.7.7** supports Python 3.11–3.14 in CI. Python is the default scheduler.
Use Node.js 22 LTS for source development. Python package versions below describe the
local environment. Check `pyproject.toml` and `deeptutor/modules/manifests/*.json`
for actual constraints, including Python-specific dependencies.

- **Core** — Python 3.11.14, Pydantic 2.14.4, Typer 0.29.5, MCP 1.30.0.
- **Server** — FastAPI 0.168.4, Uvicorn 0.58.0. SQLite stores local sessions via
  aiosqlite 0.22.1. One worker can coordinate in memory. Multiple workers require
  Redis for coordination (local Python client 6.4.0).
- **Knowledge** — LlamaIndex 0.14.26, faiss-cpu 1.16.1.
- **Web** — `web/package-lock.json` resolves Next.js 16.4.5 (App Router), React 19.2.3,
  TypeScript 5.9.3, Tailwind CSS 3.4.19 and i18next 25.8.0.
- **Desktop and video** — Electron 45.1.0 bundles the shared runtime.
  `deeptutor/agents/video_lesson/remotion/` pins Remotion 4.0.537 and React 19.3.1.
  Respect each package's React version.
- **Checks** — pytest 9.2.0, Ruff 0.16.0 (CI pin), mypy 1.13.0, ESLint 9.39.2,
  Node's test runner, Vitest 4.1.11 and Playwright 1.57.0.

## Critical Implementation Rules

### Language-Specific Rules

- **Python** — Target 3.11. Type request boundaries with existing Pydantic models.
  Propagate async cancellation and release resources in `finally`.
- Keep `deeptutor.core` limited to values and protocols. Follow `.importlinter`.
  Keep API adapters out of application, runtime, service and capability imports.
  Lazy-load optional features so core CLI and SDK imports work without them.
- **Field presence** — Serialize turns with `TurnRequest.to_payload()`. Preserve omitted
  fields versus explicit `None` or `null` across Python and TypeScript. Omitting
  `workspace_id` on a continuing turn inherits its binding. A null `parent_message_id`
  can request a root branch.
- **TypeScript** — Preserve strict mode, ES2020 and `isolatedModules`. Use `@/` for the
  web root, type-only imports for types, and `unknown` with guards for external data.
  Reuse generated contract types, shared API clients and structured `ApiError` handling.

### Framework-Specific Rules

#### FastAPI

- Define module endpoints with `APIRouter` in `deeptutor/api/routers/`. Validate requests
  and responses at the boundary. Keep business logic in application services.
- Register routers in the owning manifest with an explicit `auth` policy (`public`,
  `authenticated`, `learning` or `admin`). Check workspace and resource access separately.
- After editing router sources, run `uv run --no-sync python scripts/build_router_index.py`.
- **Schema changes require two stages.** Run `uv run --no-sync python scripts/export_frontend_contracts.py`
  then `npm --prefix web run contracts:generate`. Verify with the exporter's `--check`
  option and `npm --prefix web run contracts:check`. The web check reads existing JSON.

#### Agent runtime

- Route CLI, WebSocket and SDK turns through `TurnApplicationService`. Use the supplied
  `UnifiedContext` and per-turn `StreamBus`. Persist events before delivery. Preserve
  submission IDs, sequence numbers and cancellation. Resume from the replay cursor
  after a disconnect. Never restart a turn solely because a client disconnected.
- A **Tool** performs one model-selected operation. A **Capability** owns the whole
  turn, even with one stage. Check existing modules first. Register built-in
  capabilities in their owning manifests.
- Reuse `AgenticChatPipeline` where applicable. Emit results and costs once through
  `emit_capability_result()`. The shared loop does this when `emit_result` is enabled.
- Use `context.status_language` for progress and `context.language` for model prompts.

#### Next.js and React

- Read the relevant bundled guide in `web/node_modules/next/dist/docs/` before web
  changes. Compose pages in `web/app/`, features in `web/features/` and reusable UI in
  `web/shared/ui/`. Use Client Components for interactivity and browser APIs.
  Lazy-load heavy optional viewers with `next/dynamic`.
- Reuse hooks, stores and transports. Keep one `ChatRuntimeProvider` per route subtree.
  Keep chat and reading providers above pages inside `WorkspaceRuntimeBoundary`.
  Navigation should preserve open documents. Workspace changes reset scoped UI state.
- Use `useStagedSettings` for settings extensions. Preserve edits across navigation and
  failed Apply attempts. Discard restores live values without writing.
- Import `m as motion` from `framer-motion` under strict `LazyMotion`. Localize UI copy through i18n.
  Give icon-only buttons a translated `aria-label`. Use `@/shared/ui/Tooltip` for hints.

### Testing Rules

- Update tests for every behavior change. Prefer test-first development for defined
  behavior. For fixes, reproduce the failure, then show the regression test passing.
  Never remove or weaken tests to get a pass.
- Use `docs-for-dev/TESTING.md` to select focused tests and affected suites, lint and
  type checks. Report failures, skipped or unrun checks and verified pre-existing issues.
- **Python** — Put `test_*.py` in `tests/` or `deeptutor/learning/tests/`. Mark async
  pytest tests with `@pytest.mark.asyncio`. Reuse `tests/conftest.py`, `tmp_path` and
  temporary SQLite stores. Run Ruff and mypy for affected code.
- **Isolation** — Redirect account and workspace paths to synthetic fixtures. For
  integration tests needing defaults, set a disposable `DEEPTUTOR_HOME` before running
  `uv run --no-sync python -m deeptutor_cli init --non-interactive`.
- Stub provider calls, streams and network I/O explicitly. The LLM fixture fakes only
  configuration. Use `real_llm_resolver` when testing actual resolution. Mark external
  tests with `integration` or `redis_integration` and skip without explicit opt-in and
  required services. Markers alone do not block network calls.
- **Web** — In `web/tests/`, use `*.test.ts` for Node logic and contracts, `*.spec.ts(x)`
  for Vitest and Testing Library with `web/tests/setup/rendered.ts`, and `*.audit.ts`
  for Playwright. Run `npm --prefix web run check:fast` for web changes. Verify UI flows
  in a browser and run applicable Playwright projects separately.
- **Turns** — Assert calls, structured results and persisted state across failures,
  cancellation and reconnects. A duplicate submission while awaiting input reuses the
  turn. After `worker_lost`, a retry may start a new turn but must reuse the session
  and user message.
- **Permissions** — Cover unavailable modules and restricted tools. Test private
  resource isolation through both list and direct-ID requests from another workspace.

### Code Quality & Style Rules

- Keep changes focused. Reuse existing utilities, services and components. Match nearby
  naming, favor readable code and explain non-obvious decisions. Avoid unrelated edits.
- Follow Ruff in `pyproject.toml` for import order, 100-column formatting and double quotes.
  Use `snake_case` for Python modules, functions and variables, `PascalCase` for classes
  and `UPPER_CASE` for constants. Avoid mutable defaults.
- Follow `web/.prettierrc.json` and `web/eslint.config.mjs`. Use two spaces, single quotes
  for JS strings and no trailing semicolons. Use PascalCase components and hooks such as
  `useChatRouteSession`. Limit formatting to intended changes.
- Follow `web/.dependency-cruiser.cjs`. Avoid cycles and route page imports. Keep contracts
  independent of app code, shared modules independent of features and feature models,
  stores and transport independent of rendering layers.
- Update developer docs and README links for public behavior changes. Update the capability
  table in `AGENTS.md` for additions or renames. Put runnable examples in `docs-for-dev/examples/`.
- Regenerate contracts and schemas from their owners. Use `scripts/sync_module_requirements.py`
  for manifest-derived requirements. Never edit generated files or lockfiles by hand.

### Development Workflow Rules

- **Local setup** — Prefer the existing container setup where suitable. Use uv with
  `.venv` and npm with local `node_modules`. For a clean web install, run
  `npm ci --legacy-peer-deps` in `web/`. Match feature wheel versions to core.
  Keep secrets, runtime data, builds and caches out of Git.
- **Independent fork** — Leon works solo with AI assistance. Private changes need no
  upstream approval. Inspect status, branch and remotes first. Preserve unrelated edits.
  Verify `origin` points to Leon's repo and use `upstream` for fetch-only access to
  `HKUDS/DeepTutor` once configured. Keep `main` as the original baseline for now.
- **Branching** — Use `dev` for tested integration once set up. Tests and Repository
  Hygiene include `dev` and omit `develop`. Start dedicated `feat/`, `fix/`, `chore/`,
  `docs/` or `refactor/` branches from `dev`. Never force-push or push directly to `main`.
- **Updates** — Review stable upstream tags on `sync/upstream-vX.Y.Z` branches from `dev`.
  Inspect release notes, dependencies, migrations, CI and overlapping features. Back up
  affected data and test migrations on isolated copies. Merge the tag, resolve conflicts
  and test custom features. Preserve merge history into `dev`. Never auto-sync or overwrite
  custom work. Cherry-pick verified urgent fixes on a `fix/` branch and test before integration.
- **Review** — Inspect staged changes. Separate BMAD tooling from product work. Keep one
  change per commit and PR. Use short imperative subjects with `feat:`, `fix:`, `docs:`,
  `refactor:`, `test:` or `chore:`. Target fork PRs at `dev`. Explain what changed, why
  and how it was tested. Include UI evidence when relevant. Follow `CONTRIBUTING.md`
  for any future upstream contributions.
- **Ask first** before adding or upgrading dependencies, installing system tools, migrating
  databases, deleting files or data, destructive operations, CI/CD changes or production work.
- **Releases** — No separate fork release process is planned. Publishing, deployment and
  releases need explicit authorization. Publishing a GitHub Release can trigger inherited
  PyPI, Docker and desktop workflows. For authorized desktop releases follow `AGENTS.md`,
  wait for `verify-release` and verify both macOS DMGs, Windows installer and portable ZIP
  on the actual release. Fix and rerun failures before reporting completion.

### Critical Don't-Miss Rules

- **Settings** — Point `DEEPTUTOR_HOME` at the directory containing `data/`. Use a private
  development home. Read `data/user/settings/` through the settings service and supported
  process overrides. Root `.env` files are ignored. Never hardcode credentials, deployment
  addresses or personal paths.
- **Data scope** — Resolve paths through account and workspace services. Settings, memory
  and credentials belong to the account. Sessions, progress and outputs belong to the
  workspace. Running tasks retain their original binding when the UI switches workspaces.
- **Public files** — Serve only the exact path authorized by
  `PathService.resolve_public_output_path()`. Deny access on `None`.
- **Backups** — Stop DeepTutor and Partner processes before copying state. Include the
  whole runtime `data/` tree and every external workspace, including hidden `.deeptutor/`
  directories. Protect copies as sensitive. Live SQLite writes may still be in the write-ahead log.
- **Selections** — Missing or `null` workspace selections inherit access. An explicit
  `[]` disables the category. Empty per-turn skill or MCP picks inherit workspace access.
  Nonempty picks can only narrow it.
- **Knowledge** — Use qualified knowledge-base IDs. Explicit learning-source reads stay
  account-scoped, leave the workspace unchanged and confer no write access.
- **Private replay** — Retain `provider_response_state` and `model_turn` internally.
  Use `redact_private_message_metadata()` for public messages. Keep credentials and
  private tool evidence out of browser events, logs and errors.
- **Modules** — Distinguish installed, enabled and ready. Check tool grants and activation
  during both discovery and dispatch.
- **Cancellation** — Keep blocking work off the event loop. Clean up subscriptions, timers
  and tasks. Use explicit subprocess arguments with `shell=False` and terminate managed
  process trees on cancellation.
- **Index recovery** — Respect task ownership. After interruption, use `visible_run()`
  without rewriting the journal. Keep completed sources and mark unfinished outcomes unknown.
- **Publication** — Validate persisted LlamaIndex candidates and recheck source hashes
  before atomic publication. A partial run can yield a verified index of successful
  documents. Preserve the previous queryable version on failure. Progress alone cannot
  establish readiness.

---

## Usage Guidelines

**AI agents** — Read this guide, `README.md`, applicable `AGENTS.md` or `CLAUDE.md` files,
build configuration, nearby code and tests before implementation. Follow the rules above.
Preserve existing CI, security and architecture checks. When requirements conflict, protect
existing data and ask one focused question. Update this guide as shared patterns evolve.

**Maintainers** — Review quarterly and after stack, workflow or architecture changes.
Verify versions against manifests and lockfiles. Remove stale or redundant guidance.

Last updated 2026-12-25
