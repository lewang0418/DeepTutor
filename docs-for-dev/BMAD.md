# BMAD setup and dashboard

[Handbook](README.md) · [Branch workflow](FORK_WORKFLOW.md) · [Tooling decision](adr/001-bmad.md)

## Set up DeepTutor

Use Node.js 22.22.2 and npm. From the repository root, run these commands in
Bash or Zsh. The first install needs npm registry access or a populated cache.

```bash
./scripts/setup-bmad.sh
./scripts/start-bmad-dashboard.sh
```

Open [the dashboard](http://127.0.0.1:3000). Keep the terminal open and use
Ctrl+C to stop the server. If another instance is already listening, use
`PORT=3001 ./scripts/start-bmad-dashboard.sh`. Start a new Codex session
in the checkout and enter `$bmad-help` in chat to see available workflows.

The setup script uses the [npm lockfile](../scripts/bmad/package-lock.json)
to install BMAD Method 6.1.0 and bmad-dashboard 1.0.19 under
`.agents/bmad-cli/`. It generates Codex skills in a temporary directory
and copies missing skill directories to `.agents/skills/`. Rerunning setup
preserves the existing framework, agent customizations, skills and project
artifacts. If a version or lockfile conflicts, inspect the existing installation
before choosing how to migrate it. The script does not upgrade BMAD.

## Use another project

Pass an existing, trusted project directory to each script. Relative paths
start in your current directory. With no argument, both scripts target the
repository containing them. Each worktree needs its own setup.

```bash
./scripts/setup-bmad.sh "../School Portal"
PORT=3001 ./scripts/start-bmad-dashboard.sh "../School Portal"
```

The second dashboard is at [127.0.0.1:3001](http://127.0.0.1:3001).
Check the project name before editing a story. Each process reads one
project's files. The launcher binds to IPv4 loopback and runs in the foreground.

To make the other project independent, copy both shell scripts and the
entire `scripts/bmad/` directory into its `scripts/` directory. Preserve the
executable bits. Run setup there and keep the scripts and lockfile together
in Git. The package name `deeptutor-bmad` identifies this tool bundle.
BMAD derives a new project's name from the target directory.

For a new project, setup creates Core and Method under `_bmad/`, selects
Codex, uses English and puts project knowledge in `docs-for-dev/`. Set
`BMAD_USER_NAME` before first setup to override your system username.
Existing projects retain their [BMM settings](../_bmad/bmm/config.yaml).
Review the name and paths before sharing configuration. If the project
already has an `.agents/` directory, check its ignore rules for
`.agents/bmad-cli/` and `.agents/skills/bmad-*/` before staging files.

## Keep shared work in Git

| Files | How to handle them |
| --- | --- |
| `_bmad/` | This fork versions the framework, configuration, templates and agent customizations. Keep the two shipped memory defaults. Ignore new personal memory files. |
| `_bmad-output/project-context.md` | Keep shared development conventions current. Read this file before changing the project. |
| `_bmad-output/planning-artifacts/` | Review and commit requirements, architecture, UX, epics and approved change proposals. |
| `_bmad-output/implementation-artifacts/` | Commit stories and sprint status with the corresponding feature. Coordinate concurrent edits to shared files. |
| `docs-for-dev/` | Keep internal project knowledge here. Record significant design choices under `adr/`. DeepTutor publishes content from `docs/`. |
| `.agents/`, new agent memory, brainstorming drafts and scan state | Keep local. Review all generated material for credentials, private paths, learner data and copyrighted textbooks. |

Use a feature branch from `dev`. Keep requirement and story IDs in the PR
and link design decisions to the tests that verify them. Check the planned
changes before committing, including newly created files.

```bash
git status --short --untracked-files=all -- _bmad _bmad-output docs-for-dev
git diff -- _bmad _bmad-output docs-for-dev
git diff --cached
```

## Check the dashboard

In **Overview**, click a command under **Suggested actions** to copy its
`$bmad-…` skill name into Codex. The Agents view and empty-state hints use
the dashboard's original slash commands. For a small feature, you can start
directly with `$bmad-quick-spec` in Codex.

An empty project starts in Analysis. To populate Kanban, use
`$bmad-create-epics-and-stories` after planning, then `$bmad-sprint-planning`.
This dashboard expects numbered stories in
`_bmad-output/planning-artifacts/epics.md` and a `development_status` map in
`_bmad-output/implementation-artifacts/sprint-status.yaml`. The project
context alone supplies no cards. Use `$bmad-correct-course` to assess changes
that affect multiple stories or design decisions.

For a diagnostic check, inspect `http://127.0.0.1:3000/api/bmad-state`
locally. It includes absolute paths and may contain private story text.
Run `node --test scripts/bmad/test.mjs` to exercise installation, repeat
setup, clone restoration and two temporary dashboards. Tests use npm and
local ports. With cached dependencies, prefix the command with
`npm_config_offline=true`.
