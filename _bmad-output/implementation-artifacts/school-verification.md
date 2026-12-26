# School Learning verification

[Scope and acceptance criteria](../planning-artifacts/epics.md) · [Open pilot checks](school-pilot-checks.md) · [Pilot measurements](../planning-artifacts/prd.md#performance) · [Family setup](../../docs-for-dev/SCHOOL_LEARNING.md)

These records distinguish implementation checks from observed pilot results. Tests use disposable homes, opaque local identities, generated materials and provider doubles. No learner work, passwords, tokens or access keys belong in this log.

## Engineering coverage for SC01 and SC02

The [seven journeys](../planning-artifacts/prd.md#user-journeys) cover the 14 MVP capabilities. Each row points to examples of automated coverage. Use the [open checklist](school-pilot-checks.md) for the corresponding device, content and family evidence.

| Journey | Capabilities | Evidence and browser checks |
|---|---|---|
| UJ01 · Family setup | MVP01, MVP14 | [Access, permissions and privacy](#epic-1) · [Family workspace](../../web/tests/e2e/school-learning.audit.ts) |
| UJ02 · Textbook import | MVP02, MVP03 | [Photographs, PDF and page review](#epic-2) · [Library](../../web/tests/e2e/school-textbooks.audit.ts) |
| UJ03 · Assignment setup | MVP04, MVP12, MVP13 | [Scope, target and time limits](#epic-3) · [Assignments](../../web/tests/e2e/school-assignments.audit.ts) |
| UJ04 · Independent learning | MVP05–07, MVP10 | [Finnish and English exercises](#epic-4) · [Lesson](../../web/tests/e2e/school-learning-lesson.audit.ts) · [Achievements](#epic-8) |
| UJ05 · Mistake recovery | MVP07, MVP08, MVP10 | [Feedback and adaptation](#epic-5) · [Corrections and replay](../../web/tests/e2e/school-rewards.audit.ts) |
| UJ06 · Delayed recall | MVP09 | [Evidence and retention](#epic-6) · [Mastery](../../web/tests/e2e/school-mastery.audit.ts) |
| UJ07 · Parent review | MVP11 | [Family results and recommendations](#epic-7) · [Parent overview](../../web/tests/e2e/school-insights.audit.ts) |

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

## Epic 4

The branch `feat/school-exercises` started at `16f21cb88`. Stories 4.1–4.11 add a Finnish-first, source-bound Grade 4 workspace with typed and selected answers, drawings, optional English, confirmed drafts, checked problems and resumable private explanations. The integration also addresses findings in the existing photo, consent, navigation and recovery flows.

### Checks and evidence

- The full Python suite passed 16,924 tests and 31 subtests, with 136 skips and 68 warnings.
- `npm --prefix web run check:fast` passed 1,538 Node and 1,958 Vitest tests with 59 existing lint warnings. All 26 school Chromium cases passed.
- Scoped Ruff, mypy with imported packages skipped, ESLint, TypeScript, locale checks, architecture and import boundaries, generated requirements, OpenAPI and TypeScript contracts and documentation checks passed.
- The signed household and regression selection passed 327 tests, including two final restore-location cases added after the full run started. All 18 existing learning scenarios and 20 chat and settings scenarios also passed on the isolated Next production build. One earlier development run hit an incomplete JavaScript chunk. Rebuilding with fixed assets eliminated that failure.
- The production build and all nine route budgets passed. The pre-school sources at `3fa11b845` measured 1,120 KB for chat, 470 KB for co-writer and 361 KB for the root shell. The first feature build exceeded four route budgets and the root budget. Moving school dictionaries into the school layout and loading the modern sidebar with its layout brought the respective sizes to 1,097 KB, 432 KB and 362 KB without changing limits. The layout test now awaits the loaded slot and checks the round trip in both directions.
- A signed synthetic learner started from Today, checked a printed page, submitted the first answer and reopened the same receipt in another browser layout. Six of six exercises were completed. English translation alone left the verdict independent. The last exercise distinguished unequal or unknown wholes. Automated accessibility scans of the question, explanation and completion views found no definite violations. A generic progress label was replaced with dedicated screen-reader text. Incomplete scan results and physical assistive technology remain part of the manual review.
- A second browser run used the actual HTTP and WebSocket application, a local synthetic provider and the private lesson journal. A parent individually approved tutoring, the child requested an additional explanation, and the parent withdrew consent. The fixture accepted a bounded excerpt and checked cues only. It returned a fixed permitted cue and made no external requests.
- A version 3 archive upgraded in isolation. The version 4 household archive restored 116 files, 12 workspaces, three synthetic school profiles, two links and 58 school rows. An actual CLI attempt to restore below the active household data directory was rejected before creating the destination.
- TS09 ran the archived `d682730fd` host with five synthetic users, two guardian links, six workspace registrations, Finnish content, sessions, answers and both kinds of mastery. A baseline control and the candidate each reopened the seed in three separate processes. All 32 host file checksums and six database dumps matched their corresponding controls. Five changed bytes in each of two chat histories also changed on the baseline after trigger re-creation. The first inventory assertions were corrected to compare against the opened control and allow the single school installation row. The original seed remained unchanged. The application and tests match the baseline used for Story 1.1 at `68ff97771`. Only two BMAD scripts differ within the inspected code and build paths.
- The 661 existing OpenAPI routes kept their definitions. The school surface added 11 routes and 11 schemas. Only the two school processing-approval schemas changed among existing schemas. Ruff passed on the three shared execution files. Mypy with imported code analysed silently reported the same nine diagnostics there as the unchanged source.
- The 136 Python skips did not include any school cases. See the [baseline skip inventory](1-1-access-school-learning-within-the-existing-workspace.md#python-skips).

### Review and limits

The first review reproduced 50 seconds of billed time after five seconds of practice. Reading a finished answer, resuming a receipt or replaying a confirmation no longer starts a heartbeat. Multiple excerpts on the same printed page now reopen the assigned position, and delayed maintenance cannot reopen expired work. A separate failing test reproduced a completed photo decode lost during reordering. Functional state updates now preserve that result.

A parent’s prior notice cannot approve a replacement model on the same host. The server verifies the reviewed configuration and current relationship on approval. Existing grants require renewed review on upgrade. Restores reject overlapping destinations and missing or damaged required textbook assets. The offline copy drops generated orphan files while preserving referenced material. See the [lesson review](school-lesson-verification.md) for the item and replay checks. Educational review, provider timing and the device and family gates stay open. Academic and award consumers are checked as their epics land.

## Epic 5

The branch `feat/school-coaching` started at `217d72d8e`. Six stories add graduated hints, clarification, diagrams, corrections, independent transfer and adaptation within verified material.

### Checks and evidence

- The full Python suite passed 16,975 tests and 31 subtests, with 136 skips and 68 warnings.
- `npm --prefix web run check:fast` passed 1,538 Node and 1,964 Vitest tests with 59 existing lint warnings. All 27 school Chromium cases passed.
- Scoped Ruff, mypy with imported packages skipped, ESLint, TypeScript, locale checks, architecture and import boundaries, generated requirements, OpenAPI and TypeScript contracts and documentation checks passed.
- 376 focused Python tests and 40 school UI tests passed. Signed household tests covered source confinement, withdrawn scope, help and replay, strict, limited and flexible time stops and a generation request crossing the limit.
- A signed Chromium session against the running API submitted an incorrect ¼ versus ⅓ comparison. The learner requested a hint, opened the diagram, explained the correction and received another problem. Another comparable error led to simpler practice. Assisted success kept the simpler level. Independent success with English support restored the original difficulty. The session summary preserved seven submissions.
- The production build passed all nine JavaScript budgets. The local automated accessibility scan of the open diagram reported no definite violations. Contrast and physical assistive technology still need checking.
- Offline recovery upgraded the version-four copy with 58 school rows and 116 files in 12 workspaces. Reopening the version-five backup after practice verified 95 rows and the same files, three profiles and two family links. The original copies stayed intact.

### Review and limits

Review addressed pending adaptations after alternate entry, duplicate receipts, help disclosure, retention and verification of existing columns during the coaching migration. See [the coaching review](school-coaching-verification.md). One pre-existing narrow-screen formula scroll assertion failed intermittently in the separate Learning suite. An eight-run stress check reproduced it on both the original and new builds. All 18 Learning cases passed on the next full run and on each build in serial. The pilot still needs a Finnish reviewer, real assistive technology, appropriate task difficulty and a family trial.

## Epic 6

The branch `feat/school-mastery-progress` started at `cbe5128f8`. Seven stories connect saved responses, assistance and local observation to the five levels, progress, practice and scheduled recall. The family workflow uses separate permission checks for each child.

### Checks and evidence

- The full Python suite passed 17,028 tests and 31 subtests, with 136 skips and 68 warnings.
- `npm --prefix web run check:fast` passed 1,538 Node and 1,990 Vitest tests with 59 existing lint warnings. All 34 school Chromium cases passed.
- Scoped Ruff, mypy with imported packages skipped, ESLint, TypeScript, locale checks, architecture and import boundaries, generated requirements, OpenAPI and TypeScript contracts and documentation checks passed.
- 429 focused Python checks and 66 focused school UI tests passed. All 18 existing learning Chromium checks passed. The isolated production build met all nine JavaScript budgets. The published contracts add four school paths and a negotiated plain-text alternative to the existing selected-page response.
- A signed Chromium session selected a second assignment by due date. The learner saw a level-five target beside the untested result. Two first responses stayed unresolved until a parent identified one prior teaching event. The result then showed one assisted and one independent answer, below level one. The local automated accessibility scans of both role views found no definite violations.
- A second learner submitted a response to an assignment from a separate verified six-page PDF. Neither signed learner could open the other's session. The version-five upgrade preserved the existing 95 rows. The new offline backup and restore verified 123 files, 12 workspaces, three learners, three links and 134 rows.
- A signed controlled-clock rehearsal progressed through all five levels, including the two-day review, a seven-day teach-back and five fresh questions. Five correct delayed answers without a valid teach-back stayed at level four. Signed tests checked enrolment, authority changes, withdrawal of a required observation, partial review sets, actual delay, expired evidence, correction handling and the privacy of restored decisions.
- In a live local browser a learner went offline with an unconfirmed explanation, changed focus, stayed offline through a 30-second gate refresh, then reconnected. One save survived reload. The gate and form tests also covered a changed learner, scope or permission, a hidden tab and denied access. A parent clearing optional records saw an immediate refresh that preserved unrelated edits.
- The concurrent-workload rehearsal used only a local cue responder and disposable accounts. The first restore correctly cleared provider consent. The fixture now obtains fresh parental approval in the isolated copy. The benchmark protocol and complete timed sets belong to the family overview checks.
- On the final restored candidate the learner saw one primary action across three assignments. The button context named the correct book, date and goal. The original session and both observation decisions survived. The browser check compares the session path separately from its workspace query string.

### Review and limits

Review found and corrected stale scheduled work, cancelled observation requests restored from old copies, mismatched grading of delayed questions, exhausted simpler variants, unsaved work lost during an outage, obsolete data after a parent opt-out, indistinguishable duplicate book titles and competing primary actions. The five delayed questions check independent accuracy. The separate teach-back still requires an explanation. The selected-page preview supports keyboard scrolling and reads only the verified text of permitted regions. A test mistook the prefix of a generated session or turn ID for a rejected negative diagram value. Reproducing it with a fixed ID verified the correction. The test checks both identifiers exactly and scans all other fields. Physical-device, educational quality and observed family results remain open.

## Epic 7

The branch `feat/school-parent-insights` started at `156ca2ddf`. Parents can now inspect assignment results, support and recent activity for each authorised learner. The family overview shows one practical activity when the retained comparison evidence qualifies.

### Checks and evidence

- The full Python suite passed 17,058 tests and 31 subtests, with 136 skips and 68 warnings.
- `npm --prefix web run check:fast` passed 1,538 Node and 1,999 Vitest tests with 59 existing lint warnings. All 38 school Chromium cases passed.
- Scoped Ruff, mypy with imported packages skipped, ESLint, TypeScript, locale checks, architecture and import boundaries, generated requirements, OpenAPI and TypeScript contracts and documentation checks passed.
- All 459 focused Python and 75 focused web checks passed. The integrated OpenAPI snapshot adds one path and three schemas with no existing endpoint changes. The production web build stayed within all nine existing JavaScript budgets.
- Signed exercises with a controlled clock reproduced the days 1, 3 and 6 case. Two errors offered an easier problem. A successful response there returned to standard work. The next matching standard error triggered exactly one observation. The correction appeared beside it and the observation expired at 168 hours. Repeated submissions, a different pupil and unrelated reasoning never supplied another example. Turning reasoning collection off and back on erased the negative markers while preserving the approved positive academic verdict.
- In the production browser a parent saw one recommendation under the correct profile, keyboard-expanded the details and viewed three supporting dates and the later correction. The page focused the intended activity, linked to the right assignment and fetched revision 3 of the original textbook. A mismatched revision was unavailable. Automated axe checks of the school report and activity found zero violations. This was an automated sequence with a synthetic household.
- Offline verification of the signed rehearsal restored 123 files, 12 workspaces, three learners, three links and 161 retained school rows. No migration was required.
- The [workload record](school-workload-verification.md) keeps the pre-review comparison and the corrected build. For each, the seven browser measurements met the targets in 20 single-user and 20 household runs. Each run checked idempotent replay, confirmed persistence and the owner of the updated result. The authenticated endpoint tests also submitted and retried eight answers per child concurrently.
- All 18 existing learning browser checks passed on the first build. On the corrected production build the historical narrow formula test twice missed the first reply after keyboard navigation at `mastery-transcript-rendering.audit.ts:124`. The next complete run passed 18/18. The failure was also reproduced on the baseline during Epic 5. The existing test and learning code were left unchanged.

### Review and limits

Independent review found five issues. The report now leaves ungradable work unassessed, groups comparable errors by difficulty, excludes unrelated whole-size reasoning from recovery, removes the negative observation verdict on opt-out and pins textbook links to the verified revision. The added regression cases reproduced the defects before correction. When more than one difficulty qualifies, the parent sees one activity for the group with the most recent qualifying error. The open device, provider and observation checks include SC08 parent timing.

## Epic 8

The branch `feat/school-recognition` started at `a09086ed1`. A learner can see why a different comparable problem earned 10 XP, why a correction earned a badge and how long they remembered a skill. Achievements use confirmed work on a specific published objective. Mastery, deadlines and time controls do not depend on them.

### Checks and evidence

- The full Python suite passed 17,099 tests and 31 subtests, with 136 skips and 68 warnings.
- `npm --prefix web run check:fast` passed 1,538 Node and 2,006 Vitest tests with 59 existing lint warnings. All 43 school Chromium cases passed.
- Scoped Ruff, mypy with imported packages skipped, ESLint, TypeScript, locale checks, architecture and import boundaries, generated requirements, OpenAPI and TypeScript contracts and documentation checks passed.
- The 500 focused school, module, WebSocket, durable turn, orchestrator and capability tests passed. The full suite used `uv run --no-sync python -m pytest -q -rs tests deeptutor/learning/tests` in a new disposable home. The skip counts for all 28 reasons matched [Story 1.1](1-1-access-school-learning-within-the-existing-workspace.md#python-skips) and Epic 7.
- The production build passed all nine JavaScript budgets. The other 45 browser checks also passed. They covered existing learning journeys (18), navigation and settings (20), and module access and compliance (7). The signed learner flow passed accessibility scans on the earned acknowledgement and award history. Automated scans cover only the rendered states.
- A signed household earned XP and then the correction badge. Replaying each response returned its original attempt ID without a new announcement or award. The learner's balance rose from 10 to 20 XP. Switching accounts, including a copied route, left the sibling at zero. Finish and a hard stop preserved the summary. Turning off history cleared the relevant evidence and rewards.
- [Reward tests](../../tests/school_learning/outcomes/test_rewards.py) include concurrent delivery, a forced rollback and a clock reversal. [Delayed recall](../../tests/school_learning/integration/test_delayed_accuracy.py) kept four valid responses and one ambiguous answer unassessed. A fully assessed later check acknowledged the seven days once. [Recovery](../../tests/school_learning/integration/test_award_recovery.py) rechecked current permissions before crediting old work.
- An encrypted schema 6 archive of 123 files, 12 workspaces, three learners and three links retained 161 rows. An isolated upgrade to schema 8 added one qualifying historic award. After new work a separate recovery verified 127 files and 191 retained rows. Reopening the original archive with the previous build and a current independent receipt restored the 161 retained rows at schema 6. No in-place downgrade was attempted.
- [Operational checks](../../tests/school_learning/integration/test_operational_reporting.py) covered authorisation, access denials, duplicate answers, failed saves, storage waits and offline recovery outcomes. A signed administrator saw aggregate timings, disk and job gauges. A learner received HTTP 403. Counters live in the current process. The offline recovery command has its own verification report.
- The [workload record](school-workload-verification.md#epic-8-final-candidate) includes all timings from 20 single-user and 20 family trials. With two learners and a parent active, the 95th percentile for feedback was 123 ms for the first learner and 142.3 ms for the second. The parent overview opened in 664.8 ms at the 95th percentile. All 60 replays preserved a single saved answer. The responder was local.
- In an isolated checkout with the same locked dependencies, `npm ci`, `npm run check` and `npm test` under `packages/chat-engine` passed 76 Node tests. The three existing compatibility commands in [Tests](../../.github/workflows/tests.yml) passed 462 TypeScript-engine, 200 Python reference and 18 native-engine and router cases with the synthetic model catalogue. These overlapping suites exercised the 23 tests skipped for the missing experimental build in the main environment.
- The six touched shared Python files returned the same 11 mypy diagnostics against `b7b3c08a5` and the candidate, compared using `--shadow-file` and matching messages without line numbers. These include the nine previously reported for the turn service, WebSocket and question capability. The two others are in guardians and the module builder. All 74 school modules passed `mypy --follow-imports=silent` after tightening field and adapter types, matching the FastAPI handler signature and checking grayscale edge pixels at the crop threshold. All 3,077 Python files passed Ruff lint and format checks.
- OpenAPI grew from 677 to 679 paths and 486 to 488 schemas relative to Epic 7. The existing paths and schemas matched. No original host path changed relative to Story 1.1. All 27 offline distributions built. The school wheel contains all seven SQL migrations, and the school and router Python sources matched byte for byte.
- The historical upgrade rehearsal seeded a private home at `d682730fd`. A three-process historical control and the candidate’s first open and two restarts used separate copies. All 32 files, six databases, 62 tables and 39 original rows matched the control, including five users, two learners and six workspaces. Both versions refreshed the same two chat database headers and triggers. The untouched original retained its checksums. The [automated host test](../../tests/school_learning/integration/test_host_upgrade.py) also checks rollback.
- Docker Buildx and Compose configuration checks passed. The [local production image and isolated startup](#ar13-local-container-verification) also passed.

### Review and limits

Review corrected a missing summary at a hard time limit, an expired award suppressing fresh qualification, recognition after a clock reversal and a historic award projection that needed to respect current policy. An invalid reply from the achievements endpoint leaves Today usable. The XP rule treats a validated correction after mathematical help as an earlier assisted success only. A different, comparable initial answer must establish independence. Vocabulary and application are separate comparisons. The badge requires a labelled error puzzle and an explanation. No award changes an academic result.

The [device, family and release checks](school-pilot-checks.md) remain open. No pupil data, external model, deployment or CI configuration change was needed for these checks.

## AR13 local container verification

On 27 December 2026 (Helsinki), Docker Desktop built the existing `production` target for Linux ARM64 from the tracked inputs at `a4bee170d`. The first attempts exceeded the memory available to the frontend compiler. After raising the Docker Desktop memory limit to 16 GB, the original build completed without overrides. The local image ID was `sha256:5368dd6afbb9fee09b6924f94a3c88169c6812e5309443908eb3948383de85f2`. No image was pushed or deployed.

The test ran the default entrypoint with `--network none`, an empty temporary filesystem for `/app/data`, no published ports and no host mounts. Checks used loopback inside the container.

- Docker reported healthy. The bundled health check passed and `/health/ready` returned HTTP 200. Next.js served `/school`, `/school/today` and `/school/achievements`.
- Both FastAPI and the Next.js proxy reported School Learning installed, enabled and ready. Anonymous requests for learner access, achievements and administrator diagnostics returned HTTP 403 with `private, no-store` on both paths.
- The dedicated SQLite store reached schema 8 with rollback journaling in `delete` mode. Integrity and foreign-key checks passed. The router fingerprint and `pip check` passed.

The test used no external model. During the frontend dependency install, npm reported 37 findings (5 low, 17 moderate, 13 high and 2 critical). Runtime exposure has not been assessed. The [household deployment checks](school-pilot-checks.md) remain open.
