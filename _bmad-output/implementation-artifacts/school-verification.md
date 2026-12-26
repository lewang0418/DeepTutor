# School Learning verification

[Scope and acceptance criteria](../planning-artifacts/epics.md) · [Pilot measurements](../planning-artifacts/prd.md#performance) · [Family setup](../../docs-for-dev/SCHOOL_LEARNING.md)

These records distinguish implementation checks from observed pilot results. Tests use disposable homes, opaque local identities, generated materials and provider doubles. No learner work, passwords, tokens or access keys belong in this log.

## Epic 1

The feature branch `feat/school-family` starts at `b7b3c08a5`. The project already included the optional module and an empty authenticated Today page. This change adds the remaining household controls and isolated recovery support. The comparison point recorded in [Story 1.1](1-1-access-school-learning-within-the-existing-workspace.md) had 16,691 Python passes, 136 skips and 31 passing subtests. The optional skip groups are documented there.

### Checks and evidence

The full repeat of `uv run --no-sync python -m pytest -q tests deeptutor/learning/tests` passed 16,742 tests and 31 subtests, with 136 skips and 67 warnings. This adds 51 tests to Story 1.1 with the same skip count.

- The family suite passed 51 tests. Signed requests cover the administrator and two adults, the nine independent guardian rights, concurrent provisioning and retries, two learners, a restored provider permission, stale identities, deletion, expiry and recovery.
- `npm --prefix web run check:fast` passed 1,538 Node tests and 1,927 Vitest tests, with 59 existing lint warnings and no errors. The locale audit reported the existing possible UI literals. A first audit flagged a school key as a global translation. The corrected switch uses the school namespace.
- Fifteen Playwright scenarios passed in Chromium with the UI fixture API. Checks include Classic and Modern layouts, light and dark themes, keyboard focus, touch targets, text enlargement, denied direct visits, tab switching and a restored browser document. The test clock never substitutes for an actual family.
- A separate live run through the local Next frontend and signed FastAPI backend exercised a grant, a child link, age and goal changes, Finnish and English, creating a new learner, cancelling and confirming local removal, and replacing the cookie with a learner's identity. It reproduced a first-frame focus race in the dialog. After the fix the same run and the new UI primitive test passed.
- Import boundaries, architecture checks, generated requirements, OpenAPI export and TypeScript contracts, router ownership, documentation surface and Git whitespace checks passed. None of the 623 existing API paths or 411 existing schemas changed semantically. Ruff and scoped mypy with imported packages skipped passed on the school implementation. All 27 local distributions built offline. The school wheel contains its SQL migration.
- The backup command verified 99 files, 10 workspace registrations, two learner records and two guardian links in a disposable local runtime. Separate tests used an external workspace with hidden records and a pre-school installation. Restore checks rejected a broken upgrade, altered ciphertext, wrong key, stale or absent proof and expired snapshots. The same test suite retained sibling data after deletion, honoured a later guardian withdrawal, reopened the migrated store twice and restored the prior version under its original schema.

### Review findings

Independent review identified lost request identifiers on reload, accidental loss of later host grants, a gap between host and school writes, and stale browser identity across tabs. The fixes resume only a matching unfinished reservation, keep independent grants, commit the intended grant before updating the host and verify the current principal when opening Today. Removed processing permissions cannot reactivate an old consent.

The first full Python run found a stale router fingerprint and an invalid service callback pair. The index was regenerated and start and stop were paired by name. The three existing journal-recovery subprocess cases failed on that same run and passed in the targeted rerun without edits to upstream recovery. All 46 targeted checks then passed.

### Operational limits

Recovery verifies a separately held receipt supplied by the administrator. The person responsible for the vault must retain the latest receipt and respect archive expiry. A stale snapshot cannot attest to later decisions by itself. Provider deletion and availability are separate from local removal. The real family pilot requires further evidence as defined in the PRD.
