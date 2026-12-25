# Branches and upstream updates

[Handbook](README.md) · [Project context](../_bmad-output/project-context.md) · [Testing](TESTING.md)

Use the fork's **`dev`** for tested work. Keep **`main`** at the original
DeepTutor v1.7.7 baseline (`1961fbe95`). The inherited Tests and Repository
Hygiene workflows include `dev` and omit `develop`. Leave any existing
`develop` branch alone.

## Start a feature

Run commands from the repository root. Check for pending changes before switching
branches. If `dev` tracks `origin/dev`, fetch and fast-forward it before branching.

```bash
git status --short --branch
git branch -vv
git switch dev
git switch -c feat/exam-preparation
```

Replace the example name with the task. Use `fix/`, `docs/`, `refactor/` or
`chore/` for other changes. Run the [relevant checks](TESTING.md), stage only
the intended files and inspect `git diff --cached`. Integrate a tested local
branch by switching to `dev` and running `git merge --ff-only feat/exam-preparation`.
If the branches have diverged, reconcile on the feature branch and retest.
For a pull request, select the fork's `dev` as the base.

## Check remotes

`origin` is the developer's fork. Use `upstream` only to fetch from
[HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor). Git stores these settings
per checkout. Inspect `git remote -v` before using a new clone. If `upstream`
is absent, set it up on macOS with the same local safeguards as this checkout.

```bash
git remote add --no-tags upstream https://github.com/HKUDS/DeepTutor.git
git remote set-url --push upstream file:///dev/null
git config --local remote.pushDefault origin
git fetch --no-tags upstream
```

The local push URL deliberately points to a non-repository. Fetching leaves the
working tree unchanged. Do not push to `main`, force-push or publish a release.
Publication requires separate authorization and can trigger inherited deployment jobs.

## Test a stable update

1. Select a stable version on the [official releases page](https://github.com/HKUDS/DeepTutor/releases).
   Review its release notes. The remote branch tips can include unreleased changes.
   The example below uses the already verified baseline. Replace it with the chosen
   release. Fetch into a private reference so upstream tags stay separate from fork tags.

   ```bash
   version=v1.7.7
   release_ref="refs/upstream-tags/$version"
   git fetch --no-tags upstream "refs/tags/$version:$release_ref"
   git show --no-patch --format=oneline "$release_ref^{commit}"
   git log --oneline "dev..$release_ref"
   git diff --stat "dev...$release_ref"
   ```

2. Stop if the log is empty. Otherwise check the selected commit, dependencies,
   migrations, workflows and overlap with local features. Obtain approval before
   dependency changes, migrations or CI edits. Follow the [backup guide](DATA_STORAGE.md)
   before migrations, including external workspaces.
3. From a clean tree, work on a dedicated branch. Keep the same shell variables.

   ```bash
   git switch -c "sync/upstream-$version" dev
   git merge --no-ff --no-commit "$release_ref"
   ```

4. Resolve conflicts individually. Preserve fork behavior, review the staged diff
   and regenerate affected contracts from their source. Test in an initialized,
   disposable `DEEPTUTOR_HOME`. Compare failures with the pre-update baseline.
   If validation fails, keep `dev` untouched and investigate on the sync branch.
5. Once checks pass, preserve the merge commit and its upstream ancestry.

   ```bash
   git commit -m "chore: integrate DeepTutor $version"
   git switch dev
   git merge --ff-only "sync/upstream-$version"
   ```

   If `dev` moved, merge it into the sync branch and retest first. For a hosted PR,
   choose a merge commit to preserve upstream ancestry.

## Urgent fixes between releases

Fetch the upstream branch containing the fix. Review the exact commit and its
prerequisites. On a new `fix/` branch from `dev`, use `git cherry-pick -x` with
the verified commit ID. Run the regression test and affected suites before integrating.

## Restore BMAD in a clone or worktree

Run `./scripts/setup-bmad.sh` in each checkout. The fork tracks the BMAD 6.1.0
workflows, templates and project context. Codex skills and npm tools under
`.agents/` stay local. See [BMAD setup and dashboard](BMAD.md) for running
parallel dashboards and reviewing changes to shared artifacts.
