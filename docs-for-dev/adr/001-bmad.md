# ADR 001 — Keep BMAD projects reproducible across worktrees

**Accepted on 2026-12-25**

## Context

The fork already tracks BMAD 6.1.0 and its workflow templates. A fresh
worktree lacks the ignored Codex skills and dashboard dependencies.
DeepTutor also uses `docs/` for public content.

## Decision

Version the framework, shared project context, reviewed planning and
implementation artifacts, and the [setup scripts](../BMAD.md). Use
`docs-for-dev/` for internal knowledge. Install pinned npm tools and
generate Codex skills separately for each checkout.

The dashboard reads BMAD 6.1.0's workflow catalog and watches one project's
files per process. Use a distinct loopback port per instance.

## Consequences

Developers run setup once per checkout. They can repeat it to restore missing
skill directories without resetting the project. A version upgrade needs a
separate review of the workflow catalog, Codex names, configuration and
dashboard behavior. Run `node --test scripts/bmad/test.mjs` before accepting it.

To reverse a tooling upgrade, restore the previous framework, scripts and
lockfile together on a branch. Test in a fresh worktree and keep the original
artifacts available until the restored dashboard reads them successfully.
