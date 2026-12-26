# School Learning verification

[Scope and acceptance criteria](../planning-artifacts/epics.md) · [Open pilot checks](school-pilot-checks.md) · [Pilot measurements](../planning-artifacts/prd.md#performance) · [Family setup](../../docs-for-dev/SCHOOL_LEARNING.md)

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

## Epic 2

The `feat/school-library` branch starts at `11d9ea10d`. It adds a child-specific textbook shelf, phone and file capture, background processing, source review and correction, verification and the version 2 migration.

### Checks and evidence

- The full Python command used for Epic 1 passed 16,775 tests and 31 subtests with 136 skips and 67 warnings. The final focused run after adding the retake regression passed 89 school and module tests. Scoped Ruff, mypy and ESLint passed.
- `npm --prefix web run check:fast` passed 1,538 Node and 1,937 Vitest tests with 59 existing lint warnings. All 19 school Chromium audit cases passed. A first, overly broad browser filter selected unrelated files. The sequential book reader and 320 px Thai chat-header tests timed out on a cold server. All four cases in those two files passed on a warm repeat without changes.
- Python and web architecture, dependency rules, generated requirements, OpenAPI and TypeScript contracts, router ownership and documentation checks passed. No existing path or schema changed meaning.
- A signed parent created a book, uploaded a PDF via the live Next and FastAPI servers, compared printed pages 42 and 43 at PDF positions 5 and 6, selected a skill and verified both. A separate JPEG batch exercised retake, reorder, upload and reopening. With no provider consent the images remained unverified. The generated fixture in `tests/school_learning/pilot_material.py` matched 20/20 synthetic PDF keys on first extraction.
- WA20 single-parent engineering sample on macOS 26.4.1, M3 Ultra, 96 GiB, Node 22.22.2, Chromium 147.0.7727.15 at 1280 × 920, loopback Next development server, one Uvicorn process, the same generated JPEG and no provider. Timings in milliseconds from the HTTP 202 response to the matching visible status after two animation frames were 45, 50, 43, 53, 51, 47, 52, 58, 53, 60, 71, 66, 120, 53, 64, 59, 113, 68, 72, 61. All 20 reached review. The 19th sorted value was 113 ms against a two-second target.
- The offline upgrade used a copy of the version 1 household archive. A new backup and isolated restore verified 116 files, 12 workspaces, two profiles and two links at version 2.

### Review and limits

The retake path used to overwrite the first extraction. The new failing test reproduced this with an unreadable initial photograph and a successful second recognition. The fix preserves the initial result through retakes while updating the image, clearing verification and keeping the page in order. The physical phone, matched real pages, signed teaching review and target-device benchmarks remain [open](school-pilot-checks.md).

## Epic 3

Starting at `634321366`, `feat/school-assignments` adds assignments, approved page and section boundaries, guardian and clock checks, and recovery of privacy decisions. The separate maintenance fix is `bf8cf3723`.

### Checks and evidence

- The full Python suite passed 16,828 tests and 31 subtests, with 136 skips and 67 warnings.
- `npm --prefix web run check:fast` passed 1,538 Node and 1,946 Vitest tests with 59 existing lint warnings. All 23 school Chromium cases passed.
- Scoped Ruff, mypy with imported packages skipped, ESLint, TypeScript, locale checks, architecture and import boundaries, generated requirements, OpenAPI and TypeScript contracts and documentation checks passed.
- The latest focused suite passed 153 tests, including the additional expiry and maintenance tests. The early lifecycle check hit the test server’s active lease. With the server stopped the same check passed. A first pass of the 18 upstream learning audits timed out while polling chapter progress in the sequential book reader. All 18 passed on repeat, with no change to the reader. The schema for `SchoolToday` now contains structured assignments. All pre-existing path contracts remain in place.
- A signed parent created a private draft from the two previously verified pages, selected the Finnish comparison goal, target level three, a local Friday date, 15 minutes and a five-minute extension. Before publication the learner saw an empty Today. After publication the learner opened the source from Today and returned with Escape. A different signed account received a 404 for the same assignment. Parent review was automated and cannot establish the human timing criterion.
- Controlled-clock tests covered strict stopping, optional uncapped continuation, limited extension, concurrent devices and Helsinki calendar boundaries. Separate tests exercised duplicate selections, a missing neighbour, restricted page images, direct access, authority changes, concurrent edits and narrowing. The upgrade from schema 2 to 3 retained both verified pages. The new isolated restore verified 116 files, 12 workspaces, three synthetic school identities and two links. The third identity came from the negative access test.

### Review and limits

An older snapshot could reintroduce a previously cleared category after a later opt-in or restore a broader assignment. Privacy markers and a separately held version 2 receipt now enforce cleared categories and expiry, preserve the current day’s consumed time, reject changed access or material, and prevent external dispatch of interrupted imports. Partner workspace catalogues are included. A separate change isolates maintenance failures so one learner cannot block another’s cleanup. The browser also binds protected API calls to the current signed account. Keep subsequent lesson, mastery and [pilot checks](school-pilot-checks.md) separate.
