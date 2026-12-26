# School Learning for families

[Developer handbook](README.md) · [Storage](DATA_STORAGE.md) · [Testing](TESTING.md) · [Approved scope](../_bmad-output/planning-artifacts/prd.md)

This fork adds a browser workspace for a household practising Finnish Grade 4 mathematics. Each child signs in separately. The household administrator controls who can act as a parent. Parents can switch between English and Finnish inside School Learning without changing the rest of DeepTutor.

## Open the workspace

Use an existing [source installation](AGENT_SETUP.md) with the project environment, local accounts, the web frontend and one backend worker. Keep the installation private. Stop DeepTutor before changing module settings. On a new installation, register the first administrator on the local machine before allowing household access.

1. In the runtime home's `data/user/settings/auth.json`, enable `auth_enabled`. Keep the existing secret and account settings. Disable PocketBase for this local-account pilot. Restart after changing authentication.
2. Check the module selection in the repository root.

   ```sh
   uv run --no-sync python -m deeptutor_cli module list
   ```

   If the installed module is disabled, run `uv run --no-sync python -m deeptutor_cli module enable school-learning` with the app stopped. Its required modules are server, knowledge, parsing, questions and mastery. For a wheel deployment, use matching builds of `deeptutor-school-learning`, the required modules, core and web from this fork.
3. Start DeepTutor with `uv run --no-sync python -m deeptutor_cli start`. Use the browser address printed by the launcher. Open **School Learning** in the learning area, or append `/school` to that address. The selected local account determines the landing view.
4. For a household network, put the frontend and API behind one trusted HTTPS origin. Forward WebSocket upgrades, overwrite forwarded headers, set the exact [allowed origins](CONTAINERIZATION.md) and keep both internal ports private. Use encrypted transport between machines. Use loopback for local development.

School access is unavailable in anonymous mode. An ordinary adult account sees the entry after receiving parent authority. A learner with no work sees **Tänään** (Today) and an empty list. A copied parent URL cannot select another account.

## Set up the family

| Signed in as | Action | Result |
| --- | --- | --- |
| Administrator | In the existing account settings, create a standard adult account. Open `/school/admin` and select **Grant access** for that account. | The adult can open Family overview. School administrator status alone provides no access to the child's learning records. |
| Parent | In **My children**, choose **Add a child**. Enter a nickname and a new password. Repeat for each child. | Each new learner has a separate local identity and a link to the creator. Retry a failed creation under the same parent with the same nickname. |
| Administrator | For an existing learner, choose the parent and child in **Access to an existing child**. Select the permitted operations and save. | A link can have one or more individually selected permissions. Clear the permissions to end this school link. Use **Revoke access** to withdraw the adult's school authority. |
| Parent | Open the child's profile. Confirm age and Grade 4, set the goal, decide whether to offer English and choose a daily preference. Save and reopen the child. | For example, Emma can be 10 with the goal `Murtolukujen vertailu` (comparing fractions) and a 15-minute preference. Each sibling keeps separate settings. |
| Learner | Sign in with the learner account and open `/school/today`. Open **Mitä tallennetaan?** for the privacy explanation. | The child can see their own work and the information recorded. |

School permissions cover preferences, time, retention, external processing and correction or deletion. The other four guardian permissions also affect the existing DeepTutor account. Book and assignment management uses `assign_materials`. Reports require `view_reports`. Grant only the rights needed. An administrator may need to refresh after a change made by another administrator.

On a shared tablet, sign out before handing it over. Keep passwords out of shared browser profiles. The school pages use session memory and private responses. The service rechecks the signed-in identity and live guardian link before protected operations.

## Privacy and deletion

- Under **Collection and retention**, review required continuity data separately from optional progress, written explanations and requests to change lasting preferences. Disabling an optional category removes its records. Choose a retention interval between 1 and 3650 days. Profile details, guardian links and assigned books have separate lifetimes.
- The parent can approve or decline a proposed diagram preference. A one-time request for help does not set a permanent preference.
- **External processing** starts with all six purposes off. Recognition, embeddings, generation, evaluation, tutoring and translation require individual approval. Review the configured host and data categories before allowing a purpose. This permits an available integration to use that provider. It does not configure a provider or force a network request. Provider retention can be unknown.
- Recheck and approve providers after upgrading from an earlier school build. Changing a model or endpoint invalidates the previous decision. Replacing the shared model catalogue requires fresh approval for all purposes. Replacing the document parsing settings requires fresh approval for recognition. If a review changes while it is open, refresh the notice before deciding. A parent can withdraw an approval without sending a provider request.
- **Stored school data** shows profile activity and permits an age correction. **Delete school data** names the child and asks for confirmation. Cancel or press Escape to keep the data. A confirmed deletion clears the learner's school profile, academic records, materials and external approvals. The local sign-in, guardian relationships and limits on collection remain. An interrupted cleanup blocks access until the retry succeeds. Contact the provider separately about any copies it received.
- The background leader runs maintenance at startup and every 15 minutes while enabled. Disabling the module preserves the private store. Before reactivation, review retention and any pending deletions. The service never sends a queued request from an offline recovery check.

## Add a textbook

1. As a parent with permission to assign materials, open the child’s profile and choose **Textbooks**. Choose **New textbook**, enter the title, select mathematics and save. Each learner has a separate shelf.
2. Select **Add pages**. On a phone, use **Take a photo** on a secure connection. Keep the corners, exercises and printed number visible. When camera access is unavailable, choose files. The importer accepts JPEG, PNG, WebP or PDF up to 200 MB each.
3. Check orientation and order, retake unclear photographs and choose **Confirm and import**. Review the status beside each import. Reopen the book to continue after an interruption. If a provider may already have processed the page, choose local review to avoid sending it again.
4. Compare the printed number with the original. A printed page 42 can be item 5 in a PDF. Check the chapter, sections, wording, mathematical symbols and diagrams. Resolve missing or duplicate numbers and select the skills actually supported by each section. Save corrections and explicitly verify each page.
5. Only verified material can enter an assignment. A replacement image or edit clears the current verification. The first recognition result stays separate for the [pilot review](../_bmad-output/implementation-artifacts/school-pilot-checks.md).

Readable PDF text is extracted locally. Scans and photographs need either manual transcription or a vision-capable provider approved for recognition for this child. Even an approved model cannot verify a page. Compare visual relationships yourself before confirming any extraction.

## Set up an assignment

1. Choose **Assignments** on the child’s profile, then **New assignment**. Check the learner and textbook before choosing material.
2. In **Pages**, enter printed references such as `42–43, 48`. In **Sections**, select the specific parts of a page needed for practice. A whole book or chapter is also available. Overlapping selections count once. Review any missing, unverified or changed material in **Textbooks**.
3. Choose a Finnish goal for the verified skill, a mastery target from 1 to 5, a due date and the first recall interval. Decide whether this task may include English support. The learner’s profile can disable English across assignments.
4. With time permission, choose the daily allowance and a rule below. The profile preference supplies a starting value. An assignment has its own daily limit across devices. Active time on two devices counts once, and the day rolls over at midnight in Helsinki.
5. **Save draft** keeps the plan private. Choose **Review assignment** and check the child, distinct pages, goal, deadline, time rule and language. **Publish assignment** makes it available on the learner’s **Tänään** page. An overdue date leaves practice available within the same time limit.

| Time rule | At the daily limit |
|---|---|
| Strict | Finish for today. |
| Flexible | Finish or choose to continue without another time limit. |
| Limited extension | Finish or use the one extra allowance the parent configured. |

Open the published assignment to remove material. Preview and confirm the narrower selection. Older links will require the current version. Later textbook additions never broaden a published task. Create a separate assignment for extra material.

The learner can inspect **Omat tehtävät** (My assignments), choose **Avaa tehtävä** (Open assignment) and select a printed page. **Näytä teksti** (Show text) displays the verified wording of the selected regions. Focus the preview and use Page Down to read a tall page. Press Escape to return to the same task.

## Practise a lesson

1. Sign in as the learner. In **Tänään** (Today), find the Finnish goal and choose **Aloita** (Start) or **Jatka** (Continue). The highlighted button gives priority to unfinished work. You can also choose another available goal. One exercise opens at a time.
2. Choose **Näytä kirja** (Show book) to check the selected part of the printed page. If available, **English** adds the translated instructions beside the Finnish. Translation preserves independent work.
3. Choose or type an answer. When asked to **Perustele** (Explain), write a reason or use **Lisää suikaleet** (Add strips) to compare parts of a whole. A drawing is an additional way to show work. The app does not infer a mathematical explanation from handwriting.
4. Wait for **Tallennettu** (Saved) before switching devices. Edits awaiting confirmation live only in this tab. Choose **Tarkista** (Check) to submit. If confirmation is interrupted, keep the page open and retry the same answer to recover the result.
5. Choose **Seuraava tehtävä** (Next exercise) or **Lopeta** (Finish). The summary shows how many exercises are complete. A learner can return to unfinished work within the daily time limit.

If the connection drops, leave the exercise open. The app checks the learner and assignment again before saving. A different account, removed assignment or changed scope cannot continue that draft.

The core practice uses checked Grade 4 fraction problems and works without an external provider. With separate parental approval, the configured model can select a checked variant or explanation using a short verified excerpt and permitted mathematical cues. The learner’s name, answer, drawings and history stay out of those requests.

## Work through a mistake

1. Choose **Vihje** (Hint) for a first clue. Try **Näytä kuva** (Show a diagram), **Pienin askelin** (Small steps) or **Arjen esimerkki** (Everyday example) to change how the idea is explained. **Katso kirjan kohtaa** (See the textbook passage) opens the assigned source.
2. Choose **Korjaa vastausta** (Correct my answer) after an error. Explain what changed. If the answer is unclear, the app asks for clarification. Check the revised answer, then look back at the original and the correction in **Aiemmat vastaukset** (Previous answers).
3. After successful help, try a fresh problem without a hint. The first delivered mathematical hint marks work as assisted. Asking for an explanation that never arrives does not change how an answer counts.
4. Two independent first errors on different problems for the same goal and difficulty lead to simpler practice. A correct answer with help keeps that level. Solving a fresh simpler problem independently brings back the original difficulty. The exercise count can grow to include these extra steps.

The local hint and diagram work without provider access. **Selitä lisää** (Explain more) requires separate approval for tutoring. Closing a hint keeps the current answer. A learner can finish for now if there is no new checked problem available.

## Check progress and return for review

On **Tänään** (Today), open **Edistymiseni** (My progress). Match the book and due date. Each skill shows the highest level demonstrated, the parent's target and the latest result. **Ei vielä kokeiltu** means the skill has not been assessed. Completing the activities does not by itself establish the target.

| Level | What the learner demonstrates |
|---|---|
| 1 · Muistan | Two independent recalls on different prompts |
| 2 · Ymmärrän | A correct independent explanation in words or an equivalent diagram |
| 3 · Sovellan | At least three independent successes in the latest four different familiar problems |
| 4 · Osaan uudessa tilanteessa | Two new situations solved independently with correct reasoning |
| 5 · Osaan vielä myöhemminkin | After seven days at level 4, an independent teach-back and at least four independent successes in a set of five fresh problems |

Each level builds on the previous one. Only the first answer to a distinct problem counts towards these thresholds. English translation preserves independence. A hint or prior maths teaching makes an answer assisted. A correction can lead to another chance on a fresh problem. Expand **Miten tämä arvioitiin?** to see how the results were assessed.

Look under **Kertaus** (Review) for due work. The short check two or three days after practice is separate from the seven-day check. A missed check stays untested. A later check records the actual delay. Use **Harjoittele** to work on a gap, including after a target has been met. Progress recording must be enabled for saved evidence and scheduled reviews.

### Observe a session

A parent with permission to view reports and manage student data can open the child's profile and select **Observe a practice session**. Find the book, due date and skill, then choose **Observe next session** before the child starts a new session. Cancel the request here if plans change.

For each first answer, mark the reference and whether an adult taught the maths beforehand. Setup, encouragement and help after submission do not count as earlier teaching. Match the references in the same view. Select **Unsure** when needed. Missing or conflicting observations cannot establish independence. Keep names, answers and notes off the local sheet and discard it after matching.

## Find your achievements

On **Tänään** (Today), open **Saavutukseni** (My achievements). Each card names the skill, explains what you did and shows the date. Each published assignment has its own goals. Two assignments can use the same wording for a goal, so you might see that wording on two cards.

- **Ratkaisin itse** (I solved it independently) gives 10 XP once for each assignment goal. After a successful answer with maths help, solve a different, comparable problem correctly on your first try without a maths hint. Give a reason when the problem asks for one. You can still translate the instructions.
- **Perustelin korjaukseni** (I explained my correction) is a badge for correcting the marked mistake in an error puzzle and explaining why. Use words or the fraction drawing. The badge adds no XP.
- A successful recall check tells you how many days have passed. It gives no extra points.

Finishing a lesson, trying again or returning after a break never costs points. Your mastery level depends on the work you show. Achievements follow the same evidence and retention controls as your progress. If a parent turns off history, your achievements are cleared. If the screen is unavailable, you can still practise from Today.

## Review progress together

Open **School Learning** as a parent. Under **Learning progress**, each child whose reports you can view has a separate card. Find the book and due date, then open **See the evidence**. Expand **How was this checked?** to see how independent work, maths support, explanations and later reviews affected the result. A missing check means the skill is still untested. If you also manage assignments, **Open original page** takes you to the source.

For unit fractions, look for **Compare two equal paper strips**. It appears when three different problems for the same goal and difficulty have independent first explanations that treat the larger denominator as the larger piece. Only the preceding seven days count. A later independent correction appears beside the observation. The suggestion clears when fewer than three examples remain.

1. Select **See the activity**, then **Supporting responses** to check the dates.
2. Expand **Practise together**. Fold two equal strips into thirds and quarters and ask which single piece is bigger and why.
3. Use **Edit assignment** if you have permission to change the work, or **Keep observing** to return to the family overview.

Reports refresh while you keep the page open. An interruption marks the last confirmed summary and hides its details until access is confirmed. Select **Try again** after reconnecting. If learning history is off, the card explains why no results are shown.

## Storage and recovery

The dedicated store is `$DEEPTUTOR_HOME/data/system/school-learning/school_learning.sqlite3`. Assets are in the adjacent `assets` directory under the learner's opaque ID. Keep `data/system` out of public file routes, agent mounts and shared folders. The existing account, grant and guardian stores remain authoritative for local identity. The school database contains links and permissions, rules for retaining school data, versioned schema state and opaque audit records.

Use a separate private vault and key location. Do not put keys, receipts, backups or learner files in Git. These commands illustrate an **offline rehearsal**. Stop the API, frontend, CLI tasks, partners and other writers. The command also takes DeepTutor's exclusive environment lease. Use a disposable copy for testing. The backup includes the entire runtime `data` tree with all accounts, hidden files, settings and credentials. It also includes registered external workspaces, including their hidden `.deeptutor` data. Review the external paths with the household administrator first.

Set `DEEPTUTOR_HOME` to the source home, `VAULT` to an existing private directory outside the installation and `KEY` to a new private key path outside the vault and all workspaces. Run key generation once per installation. The vault writer refuses to overwrite a file. Choose a unique filename for every new archive and every policy refresh.

```sh
school_recovery() {
  uv run --no-sync python -m deeptutor.school_learning.recovery --key-file "$KEY" "$@"
}
school_recovery keygen
ARCHIVE="$VAULT/before-upgrade-$(date -u +%Y%m%dT%H%M%SZ).dtb"
school_recovery backup "$ARCHIVE" --kind upgrade
POLICY="$VAULT/policy-$(date -u +%Y%m%dT%H%M%SZ).dtp"
school_recovery policy "$POLICY"
```

If a workspace lives outside `data`, append `--workspace "/absolute/registered/path"` to the backup command for **each** external registration, including private partner workspaces. The program fails closed on missing registrations, symlinks, overlapping roots or an unresolved grant. The archive uses [Fernet authenticated encryption](https://cryptography.io/en/latest/fernet/) for the inventory and bounded file chunks. Keep the key separately. Losing it prevents recovery.

Keep the latest policy file and the receipt printed by `policy` independently of the snapshot. Refresh them from the authoritative installation with all writers stopped after privacy or access changes and just before a restore. The current recovery command reads the previous schema without upgrading the source. Use it to issue a fresh version 2 policy even for an older archive. It includes opaque markers for cleared data, source and assignment revisions, current-day usage and host permissions. An older archive and an old matching receipt cannot tell you about decisions made since then. **If the latest decisions cannot be established, leave the copy offline.** Never use a receipt found inside an old snapshot as proof of currency.

For each refresh, repeat the last two lines with a fresh timestamp. Keep the corresponding receipt and filename together in the independent index. Set `ARCHIVE` to the selected snapshot, `POLICY` to the latest policy file and `CURRENT_RECEIPT` to its independently recorded value. Choose a **new private directory** for `CANDIDATE` outside the runtime data and all registered workspaces. Leave `DEEPTUTOR_HOME` pointing to the offline source until verification succeeds. Run the following from the candidate build.

```sh
school_recovery restore "$ARCHIVE" "$CANDIDATE" \
  --policy "$POLICY" --current-receipt "$CURRENT_RECEIPT" --upgrade
```

The verifier checks file digests, registration IDs and owners, rebases restored workspace paths beneath the isolated destination, verifies database integrity and compares all prior school rows through migration. It applies current deletions, guardian restrictions, collection rules and expiry. It removes unreferenced generated files from the offline copy, checks the retained textbook images and required original uploads against their recorded checksums, clears external approvals and reopens the store twice. Reapprove each provider explicitly after review. Changed identities or account credentials require an up-to-date backup. An invalid destination is refused before extraction. A failed verification leaves the candidate in quarantine. Do not remove the marker to bypass a failed verification.

If source revisions, assigned material, profile settings, observed teaching decisions, credentials or grants have since changed, an older snapshot can be unsuitable. The verifier leaves it offline. Use a current household backup. Restoring drops observation requests that were cancelled, consumed or lost permission. A category cleared before a later opt-in stays cleared. Restored imports can run locally only. An interrupted provider call needs review before further processing.

The verifier rebases registered paths and gives each custom workspace catalogue a private creation directory. Before starting the candidate, review `DEEPTUTOR_WORKSPACE_ALLOWED_ROOTS` and any deployment path overrides. Remove references to the original installation from the candidate environment. If non-admin users need external directories, allow only the specific restored paths that the administrator has approved for shared use. Never allow the entire backup or runtime directory. Test each registration under its actual owner.

To rehearse rollback, use the matching previous build, the verified pre-upgrade archive, a **new** destination and the latest policy receipt. Run the restore command without `--upgrade`. The previous recovery tool must understand the current policy format. If it cannot, keep the restored copy offline. Never replace the current receipt with an older one. Check the reported file, workspace, learner and relationship counts. Confirm both children and their expected permissions in isolation before using the restored home. The command never replaces the running installation. Keep the restored external directories together with their rebased runtime home.

Daily archives default to seven days. Weekly archives (`--kind weekly`) default to 28 days. Setting `--days N` replaces that default with a shorter or longer interval. The shortest applicable parental retention limit always caps the lifetime. Keep the verified upgrade copy through acceptance within that limit. The verifier rejects expired archives. Configure the vault’s retention policy to dispose of expired copies and replace the independent index securely. The recovery command does not create scheduled backups or purge the vault.

### Upgrade from an earlier school installation

Schema 8 adds recognition. The family reports in Epic 7 use the existing schema 6. Use the offline upgrade procedure above for an existing store. On the first verified upgrade, DeepTutor checks the current policy and the approved assignments before it credits any qualifying earlier work. A restored achievement shows the original date. It does not play a new celebration. Verify both the balance and the access rules in the isolated copy before choosing whether to switch installations.

### Monitor an isolated installation

As the household administrator, open `/api/school/admin/diagnostics` on the same signed-in origin. The endpoint returns aggregates for troubleshooting. Avoid sharing the response outside the installation.

- The latency buckets cover school HTTP requests, answer feedback including authorisation and commit, provider calls and the wait to begin a database transaction. Each count covers one interval through the corresponding upper bound in milliseconds. The final bucket has no upper bound.
- Counters include authorisation denials, busy or locked storage, failed draft and answer requests, duplicate answer and help submissions, and imports that fail or need manual reconciliation. Invalid answers, ordinary time stops and validation errors do not count as storage failures.
- Job counts and disk space are read when requested. An unavailable gauge is `null`. Check pending imports, expired leases, help turns and unfinished maintenance. Reconcile an uncertain external delivery before deciding whether to try again.

Counters and timing buckets reset when the process restarts. Offline backup and restore run in separate processes. **Use each recovery command's exit status and verification report** for those operations. A zero in the server's counters says nothing about a separate recovery process. Keep the latest receipt and the private verification report with the household operator.

## Verification

Run the following checks from the repository root with a disposable `DEEPTUTOR_HOME`. Stop any running DeepTutor instance sharing the Python environment before lifecycle tests.

```sh
uv run --no-sync python -m pytest -q tests/school_learning tests/modules/test_school_learning.py
uv run --no-sync python -m mypy --follow-imports=silent deeptutor/school_learning deeptutor/api/routers/school_learning
uv run --no-sync python scripts/check_architecture.py
uv run --no-sync python scripts/export_frontend_contracts.py --check
npm --prefix web run check:fast
```

For the UI audit, start the web app locally, set `WEB_BASE_URL` to the loopback frontend address and run the installed browser tests from `web/`.

```sh
npx --no-install playwright test 'tests/e2e/school-[^/]*\.audit\.ts' --project ui-audit --workers=2
```

Use synthetic accounts and provider stubs. The [engineering record](../_bmad-output/implementation-artifacts/school-verification.md) maps all seven journeys to their tests. Record results on real devices, reviewed photo and PDF pairs, provider timings and family observations separately using the [open pilot checklist](../_bmad-output/implementation-artifacts/school-pilot-checks.md) and [measurement procedure](../_bmad-output/planning-artifacts/prd.md#performance).
