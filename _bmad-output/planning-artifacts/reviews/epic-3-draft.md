# Epic 3 batch review

Draft for approval · [Inventory and approved stories](../epics.md) · [Assignment example](../prd.md#uj03-parent-creates-an-assignment) · [Architecture](../architecture.md) · [UX](../ux-design-specification.md)

## Epic 3: Parent-Controlled Learning Assignments

Alex can turn verified Grade 4 mathematics material into an assignment for Emma. He controls the source, objective, deadline, mastery target and daily time policy. Emma can find the published assignment and inspect the permitted original material. UJ03 covers FR14–20.

**Delivery boundary.** Use Epic 1 identity and guardian permissions and Epic 2 verified source revisions. Do not expose a draft to a learner. Before publication exists, exercise the scope and time services with synthetic assignment contexts and a controlled clock. Test them again through published assignments in this epic. Later stories must rerun those same cases through real exercise, tutoring, replay and assessment paths. A contract test alone cannot establish pilot readiness.

**Shared acceptance conditions.** Apply AR01–07, AR10, AR12–14 and NFR08–14, NFR21–30 where applicable. Enforce current authority, child link and operation grants on every call. Reject unauthorised direct IDs and preserve sibling isolation. Reuse workspace components, typed clients and protected storage. Test affected forms with keyboard, touch, accessible errors, Finnish labels and both layouts. Use synthetic data, versioned changes only as needed and reversible upgrade checks. No schema or dependency changes are authorised by this draft.

**Proposed handling of open choices.** Ask for a time mode when no parent preference is saved. A deadline conveys when work is due. It does not automatically lock the assignment. When multiple assignments exist, this batch enforces each configured assignment allowance across devices. A household-wide cap shared across assignments would require a separate decision.

### Story 3.1: Start a private assignment from verified material

As a linked parent with assignment permission,
I want to choose a child and verified parts of their textbook,
So that I can prepare exactly the work I intend to assign.

**Acceptance Criteria:**

**Given** Alex has access to Emma and another learner
**When** he starts an assignment for Emma and selects a book
**Then** only Emma’s authorised books are offered and he can select a whole book, chapter, section, individual page or printed page range
**And** changing the learner clears incompatible selections and rechecks access.

**Given** printed pages 42–49 are verified
**When** Alex chooses that range and also selects page 45
**Then** the preview of the selection counts eight distinct pages and shows their printed references
**And** switching between the Pages and Sections views preserves the intended selection without adding neighbouring content.

**Given** a requested range includes an unverified page 45 or a missing page
**When** Alex reviews the selection
**Then** the editor names the affected page and offers a route back to verification without silently shrinking the range
**And** the draft remains private and ineligible for publication. An empty or reversed range is also invalid.

_References — FR14, FR19 · DR08, DR10 · UX-DR6, 30, 51, 186–188, 219 · DM05–06_

### Story 3.2: Set the learning objective, target and deadline

As Emma’s parent,
I want to describe the skill to practise and select the expected level and due date,
So that Emma can understand the goal and I can review what I asked her to learn.

**Acceptance Criteria:**

**Given** a draft for Emma with verified fractions material
**When** Alex enters a matching objective and chooses a Friday deadline
**Then** the saved draft presents the same local calendar date and a Finnish child-readable goal naming an observable skill
**And** Alex can reopen and edit it without reselecting the material.

**Given** the approved five-level rubric
**When** Alex saves each target in turn
**Then** the editor round-trips Remember, Understand, Apply, Advanced and Deep mastery as levels 1–5 with their corresponding outcomes
**And** changing a goal creates no evidence or awarded level. The target and any untested status remain distinct.

**Given** a missing objective, an invalid date, an unsupported level or an objective outside the selected material
**When** Alex requests a readiness check
**Then** the draft cannot advance as valid and the relevant field explains what needs correction
**And** valid entries are preserved. An unresolved source match requires review before publication.

_References — FR15–16, FR19 · BR05 · NFR20 · UX-DR6, 31, 82, 110, 183–187, 191 · DM07_

### Story 3.3: Choose a daily allowance and continuation rule

As a parent with learning-time permission,
I want to choose how long Emma practises each day and what happens at the limit,
So that time controls reflect our family’s routine.

**Acceptance Criteria:**

**Given** Emma has a 15-minute preference
**When** Alex opens the time section
**Then** it shows the inherited allowance, distinguishes it from the deadline and explains all three time modes
**And** a missing mode requires a choice. Changing the assignment leaves the underlying profile unchanged.

**Given** strict, flexible and limited-extension modes
**When** Alex saves and reloads each configuration
**Then** the stored duration is 900 seconds for 15 minutes, with a separate 300-second maximum extension only when five additional minutes were chosen
**And** switching away from limited extension removes any active extension. Content scope stays strict for every mode.

**Given** a zero or negative duration, a missing or non-positive limited extension, or a caller lacking time permission
**When** the update reaches the server
**Then** invalid settings receive field errors and unauthorised changes are denied
**And** the last valid time policy remains unchanged.

_References — FR17–18 · DR26 · UX-DR27, 31, 47, 112, 183–187 · GP02, AR10_

### Story 3.4: Respect one daily allowance across devices

As a learner,
I want the same remaining time when I change devices,
So that I can finish or continue according to my parent’s chosen rule.

**Acceptance Criteria:**

**Given** a controlled clock and a 15-minute allowance
**When** activity reaches 900 seconds
**Then** strict mode ends practice and offers only Finish, flexible mode offers Finish or voluntary continuation without an extra cap, and limited extension offers Finish or the authorised extra time
**And** a five-minute extension stops at 1,200 seconds, including after a reconnect. The server refuses additional practice once a hard limit is reached.

**Given** Emma is active on a tablet from 10:00 to 10:10 and a laptop from 10:05 to 10:12 on the same assignment
**When** the server reconciles the intervals
**Then** it records 12 minutes and shows three remaining from a 15-minute allowance
**And** refreshing, switching devices or repeating the same heartbeat neither resets nor doubles the total.

**Given** a stale device and an active interval crossing midnight in Europe/Helsinki
**When** the configured activity timeout expires or the local day changes
**Then** stale activity ends at the configured cutoff and the interval splits at local midnight
**And** tests cover both daylight-saving transitions, preserve another learner’s independent balance and verify that changing the browser clock cannot extend practice.

_References — FR17–18 · NFR24, NFR28 · SC12, TS06, DR26 · UX-DR47, 112, 119, 206 · DM15, architecture AV06_

### Story 3.5: Keep every school request within the selected material

As a parent,
I want the same textbook limits to apply to every learning operation,
So that Emma cannot receive material I excluded.

**Acceptance Criteria:**

**Given** a verified PDF with assigned pages 42–43 and an excluded neighbouring page 44
**When** a synthetic consumer requests search, generation, explanation, hints, feedback, translation or source inspection
**Then** the server resolves the permitted revisions from the assignment and supplies no content or source links from page 44
**And** an altered client page list or permission to read the underlying book cannot expand the assignment.

**Given** two sections share one printed page and only one section is selected
**When** the source resolver prepares a preview, retrieval result or provider payload
**Then** only the selected text and permitted visual regions are included
**And** the request fails closed when the boundary cannot be verified. No complete source PDF is sent as a fallback.

**Given** a selected source revision becomes unverified, superseded or inaccessible
**When** a consumer requests it again
**Then** the resolver withholds stale content before display or external dispatch and returns an actionable review state
**And** the same tests pass for cached references and for all three time modes.

_References — FR14, FR19–20 · NFR08, NFR10, NFR17–18 · SC10, DR08, DR10, DR14 · UX-DR51, 109, 173, 222 · architecture AV02–04, AV15. Extend the material-level policy in deeptutor/multi_user/learning_access.py with school-specific scope checks._

### Story 3.6: Preview and publish an assignment once

As a linked parent,
I want to check the assignment before Emma receives it,
So that I can catch mistakes without restarting setup.

**Acceptance Criteria:**

**Given** a complete draft
**When** Alex previews Emma’s fractions assignment
**Then** the dedicated preview shows the learner, textbook, verified printed pages or sections, objective, Level 3 Apply target, Friday deadline, optional English, 15-minute allowance, chosen time mode and strict content boundary
**And** returning to edit preserves valid fields. Emma cannot access the draft.

**Given** two verified pilot pages and an authorised parent
**When** the observer times the path from beginning assignment creation through confirmed publication
**Then** elapsed time is less than 120 seconds
**And** one published assignment is retrievable by the intended learner. Record the two-page pilot separately from the eight-page example.

**Given** the publication acknowledgement is lost or the source changes after preview
**When** Alex resubmits the same unchanged request or tries to publish a stale preview
**Then** an authorised retry returns the original publication exactly once, while a stale unpublished draft requires fresh review
**And** server validation blocks invalid material, missing fields and revoked permissions without a partial publication.

_References — FR14–19 · NFR22, NFR27 · SC04, US09, WA25 · UX-DR6, 32, 69, 102, 177–178, 189, 204 · API12–13_

### Story 3.7: Find the right assignment and understand its goal

As a learner,
I want to find my assigned work and see the goal, due date and time policy,
So that I know what I am expected to practise.

**Acceptance Criteria:**

**Given** a published assignment, a private draft and an assignment for a sibling
**When** Emma opens My Assignments or Today
**Then** only her published work appears, with the Finnish goal, deadline, target, textbook, permitted references and time rule matching the parent preview
**And** the task opens its details with one primary action and reveals no model configuration or empty chat prompt.

**Given** an authorised parent and a learner viewing their respective lists
**When** Alex filters by child, subject and status or Emma uses a simple permitted filter and returns from details
**Then** each list retains its filters within the current authorised session
**And** empty results and counts reveal no protected assignments.

**Given** the deadline passes or a new local day begins
**When** Emma reopens the details
**Then** the displayed due date remains consistent with the parent’s selection and the time indicator uses the server balance
**And** a date change alone never changes the assigned pages, mastery evidence or time mode.

_References — FR14–18 · NFR08–09, NFR24 · BR05 · UX-DR3, 47, 51, 82, 104–105, 182, 198, 217–222_

### Story 3.8: Inspect the assigned original source safely

As a learner,
I want to see the original textbook material behind my assignment,
So that I can check the source without losing my place.

**Acceptance Criteria:**

**Given** printed page 42 is at PDF position 5 and a second verified book uses photographs
**When** Emma opens the source for each assigned reference
**Then** every reviewed case opens the correct original revision, printed number and permitted region with the mathematical notation and visual relationships intact
**And** unrelated pages, sections, thumbnails and raw file downloads are inaccessible even by direct URL.

**Given** narrow and wide layouts
**When** Emma opens and closes the source by touch or keyboard
**Then** a narrow layout provides a returnable full-width view and a wider layout supports side-by-side inspection
**And** returning restores the originating control, current location and any draft supplied by the host. A synthetic host verifies draft preservation before the exercise UI is available.

**Given** the original is unavailable or access has been revoked
**When** the source is reopened
**Then** the viewer explains the permitted recovery action without exposing protected content
**And** it never substitutes a nearby page or an unrestricted document.

_References — FR19–20 · NFR17–18, NFR25–26 · DR14 · UX-DR38, 107, 197, 203, 229–230, 242–243, 248_

### Story 3.9: Narrow a published assignment without exposing old material

As an authorised parent,
I want to revise a published assignment safely,
So that Emma’s next action reflects the current scope even on an already-open device.

**Acceptance Criteria:**

**Given** an assignment covering pages 42–49
**When** Alex previews and confirms a reduction to pages 42–43
**Then** the server advances the scope version and subsequent requests see only those two pages
**And** cancelling the change preserves the previous version and selection.

**Given** a device previously opened page 45 and a synthetic replay contains content from that page
**When** Emma refreshes, reconnects, uses Back or asks to resume after the reduction
**Then** the viewer clears inaccessible material and further protected reads, cached responses, replay and queued provider dispatches exclude page 45
**And** the current assignment can reopen within its new scope without resetting already-consumed time.

**Given** two authorised editors opened the same revision
**When** the second saves after the first committed a change
**Then** the stale write receives an HTTP 409 conflict and a reload path
**And** the newer revision remains intact. A revoked editor is denied before any current details are disclosed.

_References — FR14–15, FR19–20 · NFR08–10, NFR14, NFR18, NFR24 · SC10 · UX-DR109, 173, 187, 190, 198, 205, 262 · API13–14, DI03–04_

## Batch review notes

Epic 3 ends at published assignment details and authorised source inspection. Epic 4 adds interactive exercise delivery and actual answer recovery. Epic 5 verifies scope in progressive help and Epic 6 verifies the configured target against assessed evidence. Repeat SC10 and SC12 across those paths before the student pilot. The only approved Epic 3 scope is Finnish Grade 4 mathematics.
