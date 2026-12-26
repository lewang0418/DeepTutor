# Epic 7 batch review

Draft for approval · [Requirements and approved stories](../epics.md) · [PRD](../prd.md) · [Architecture](../architecture.md) · [UX](../ux-design-specification.md)

## Epic 7: Parental Insights and Intervention

Alex can see each authorised child’s progress, identify a recurring difficulty and choose one practical response. UJ07 uses Epics 1–6. Reuse the read-only projection pattern in guardian_reading.py after current school authorisation. Only permitted records contribute. Keep family observation notes outside DeepTutor.

**Shared acceptance conditions.** Apply the approved school access, retention, time and verified-source policies at every read, write, dispatch and replay. Use synthetic fixtures, controlled clocks and stubbed providers for automation. Introduce only records needed by each story. Verify affected migrations and rollback on isolated copies, regression-test existing functionality and check both layouts, themes, Finnish copy, touch and keyboard access. Record real pilot results separately.

### Story 7.1: See each authorised child’s progress together

As a linked parent,
I want a family overview organised by child,
So that I can see who needs attention without opening every answer.

**Acceptance Criteria:**

**Given** two linked learners and one unrelated account
**When** Alex opens Overview with view_reports for both children
**Then** each linked child has a separate card with assignment progress, activity and assessed objectives
**And** the unrelated learner is absent from records, counts, filters and direct-ID responses.

**Given** a new child with no activity and a child whose results are unavailable
**When** the overview loads
**Then** no activity and load failure have distinct messages
**And** retrying one card does not replace the other child’s results.

**Given** the WA21 benchmark under individual and concurrent family workloads
**When** the parent opens the dashboard in 20 trials per workload
**Then** the 19th sorted time to visible results is at most three seconds in each workload
**And** all errors and timeouts are recorded and neither a spinner nor an empty shell counts as results.

_References — FR43 · NFR07–09, NFR14 · WA08, WA21 · UX-DR10, 33, 70, 127, 195_

### Story 7.2: Inspect the evidence behind one objective

As a parent with report permission,
I want to open a child’s objective and see the evidence,
So that I can distinguish time spent from demonstrated understanding.

**Acceptance Criteria:**

**Given** a completed assignment with mixed independent and assisted work
**When** Alex opens its details
**Then** he can see completion, mastery target, demonstrated level, recent activity and permitted assistance evidence separately
**And** the matching original source opens only if his current permissions allow it.

**Given** only one assisted success and no delayed check
**When** Alex inspects the objective
**Then** the view reports insufficient independent evidence and untested retention
**And** it shows neither a mastery claim nor a recurring difficulty.

**Given** access to one child is revoked while a report is open
**When** Alex navigates back, refreshes or resumes
**Then** the protected detail disappears and subsequent requests are denied
**And** other authorised reports still work and deleted observations cannot reappear.

_References — FR43 · BR08 · NFR08–10, NFR13, NFR20 · UX-DR33, 45, 70, 125, 127, 216_

### Story 7.3: Identify a recurring misconception without labelling the child

As a parent,
I want to distinguish a recurring reasoning error from a one-off mistake,
So that I can intervene only when there is sufficient evidence.

**Acceptance Criteria:**

**Given** Emma independently explains on days 1, 3 and 6 that a larger denominator means a larger unit fraction on three distinct first responses for one objective
**When** the third qualifying response arrives
**Then** one active observation describes that reasoning on day 6
**And** the first and second responses alone generate no flag or diagnostic label.

**Given** duplicate submissions, corrections, assisted errors, missing reasoning, different misconceptions or other children’s attempts
**When** the evaluator counts the preceding 168 hours
**Then** none of those events supplies a missing qualifying response
**And** a translation-only attempt remains independent and distinct learner and objective histories never combine.

**Given** a later independent correction and an active observation
**When** Alex reviews it before and after the oldest qualifying response leaves the rolling window
**Then** the correction is visible alongside the observation while active and the flag clears once fewer than three remain
**And** disabled, expired or deleted history is excluded immediately and in-session assistance remains available.

_References — FR44 · FR29 integration · BR08 · DR23 · NFR13, NFR20, NFR22 · UX-DR71, 115, 117, 136_

### Story 7.4: Choose one practical activity for a difficulty

As a parent,
I want a short recommendation tied to the observed mistake,
So that I can help with an activity I understand.

**Acceptance Criteria:**

**Given** an active unit-fraction observation
**When** Alex opens the recommendation
**Then** one suggested activity asks him to fold two equal strips into thirds and quarters and invite Emma to explain which piece is larger
**And** the card identifies the supporting objective and permits practising together, editing the assignment if authorised or continuing observation.

**Given** no active pattern or a cleared flag
**When** the recommendations refresh
**Then** a stale intervention disappears and ordinary practice can continue
**And** no unsupported diagnosis, out-of-scope material or silent assignment change is introduced.

**Given** a known recurring difficulty on a desktop or tablet
**When** an observer times the parent from opening Overview to naming the difficulty and one matching action
**Then** the correct pair is identified in under 60 seconds per tested child
**And** record the result separately from page-load latency and keep family comparison notes outside the application.

_References — FR44–45 · BR06 · SC08 · NFR27 · UX-DR10, 34, 71–72, 79, 103, 115, 127, 136, 261_

### Story 7.5: Keep family results current while children practise

As a linked parent,
I want an open dashboard to update safely,
So that I can review progress while both children are learning.

**Acceptance Criteria:**

**Given** two students submitting distinct results while a parent reviews progress
**When** the next successful automatic refresh completes
**Then** each result appears under the correct profile without manual reload
**And** there are no lost or duplicate submissions, wrong-child updates or cross-account disclosures.

**Given** out-of-order responses or an interrupted refresh
**When** the dashboard receives an older response after a newer one
**Then** it preserves the latest authorised results and indicates a pending refresh or error
**And** after account switch, logout or revocation all late responses for the old scope are discarded.

**Given** the approved single-user and family benchmarks
**When** the performance suite runs separately for each workload
**Then** all applicable NFR01–07 targets hold with the PRD trial procedure
**And** provider latency is reported separately and simulated failures never stand in for live timings.

_References — FR43–45 · NFR07–09, NFR14, NFR22, NFR28 · WA27, WA35 · UX-DR33, 70, 127, 262_
