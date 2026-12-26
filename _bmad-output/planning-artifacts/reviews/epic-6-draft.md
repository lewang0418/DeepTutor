# Epic 6 batch review

Draft for approval · [Requirements and approved stories](../epics.md) · [PRD](../prd.md) · [Architecture](../architecture.md) · [UX](../ux-design-specification.md)

## Epic 6: Knowledge Mastery and Retention

Emma can see what she demonstrated, what still needs evidence and when to review. UJ05–06 build on Epics 4–5. Keep the existing Mastery Path score intact. Evaluate the [school rubric](../prd.md#five-mastery-levels) per objective and rule version. Each level requires all earlier levels. Delayed evidence may be tested with a controlled clock before a live pilot.

**Shared acceptance conditions.** Apply the approved school access, retention, time and verified-source policies at every read, write, dispatch and replay. Use synthetic fixtures, controlled clocks and stubbed providers for automation. Introduce only records needed by each story. Verify affected migrations and rollback on isolated copies, regression-test existing functionality and check both layouts, themes, Finnish copy, touch and keyboard access. Record real pilot results separately.

### Story 6.1: Distinguish independent work from aided practice

As a learner,
I want my progress to reflect how I solved a problem,
So that I can see when I needed less help.

**Acceptance Criteria:**

**Given** distinct questions with accurate, translated, assisted and corrected answers
**When** Emma reviews the results
**Then** each first submission has one outcome and its own assistance classification
**And** translation alone preserves independence while a prior mathematical hint, worked solution or recorded adult teaching makes it assisted.

**Given** a family reports off-screen teaching for a reviewed test case
**When** the evaluator receives that evidence
**Then** the response is classified as assisted without requiring school records or personal details
**And** an ambiguous classification stays unresolved and no independent success is inferred from it.

**Given** the same response is replayed with XP, a self-report or a correction
**When** the evidence history is recalculated
**Then** none adds a qualifying first response
**And** a permitted correction remains distinct as ML8 and assisted success can still contribute to practice accuracy.

_References — FR35–36 · ML1, ML4, ML6, ML8 · BR01 · NFR13, NFR20, NFR22 · UX-DR65, 110, 125, 131_

### Story 6.2: See the difference between remembering and understanding

As a learner,
I want recognition for recall and explanation,
So that I know what I still need to demonstrate.

**Acceptance Criteria:**

**Given** an objective with no qualifying observations
**When** Emma opens its indicator
**Then** untested is distinct from an assessed objective with insufficient evidence
**And** a parent-selected goal does not grant a level.

**Given** one correct independent recall
**When** the same prompt is repeated and then a distinct recall succeeds independently
**Then** only the second distinct qualifying prompt establishes Level 1 Remember
**And** the rubric version and supporting outcomes can be reproduced from permitted history.

**Given** Level 1 is established
**When** Emma independently explains the relationship and why it holds without contradiction
**Then** one valid explanation or equivalent drawing establishes Level 2 Understand
**And** a correct choice alone stays at Level 1 and ambiguous reasoning invites another prompt.

_References — FR34–36 · ML1–2, ML4, ML6 · DR27 · NFR20 · UX-DR45, 65, 121, 132, 143, 216_

### Story 6.3: Demonstrate application on familiar and unfamiliar problems

As a learner,
I want to see whether I can use a concept in new situations,
So that my progress reflects more than memorised answers.

**Acceptance Criteria:**

**Given** Level 2 and three successful familiar problems
**When** the latest-four assessment is evaluated before and after the fourth distinct problem
**Then** no award occurs before four and at least three independent correct first responses in that window establish Level 3 Apply
**And** a translated correct answer, one assisted correct answer and two independent correct answers qualify while two assisted answers do not.

**Given** Level 3 and two distinct unfamiliar applications
**When** Emma solves both independently with valid reasoning on each
**Then** Level 4 Advanced is established
**And** one unexplained response or two attempts on the same item are insufficient.

**Given** an explanation identifies that loaf sizes are unknown
**When** the unfamiliar application is reviewed
**Then** reasoning and unfamiliar transfer are recorded separately
**And** a replay or later isolated error cannot erase the highest demonstrated level and the latest result remains visible.

_References — FR34–36 · ML1–4, ML6 · BR04 · NFR20 · UX-DR45, 77, 90, 110, 132_

### Story 6.4: Find untested objectives and practise remaining gaps

As a learner,
I want to see which assigned skills still need work,
So that I can choose the next permitted practice activity.

**Acceptance Criteria:**

**Given** three assigned objectives with two assessed and one untouched
**When** Emma opens progress
**Then** coverage shows two of three and names the untested objective
**And** the assignment cannot meet its mastery target until every assigned objective reaches it.

**Given** one assisted attempt and no delayed check
**When** Emma reviews the skill
**Then** independent application needs more evidence and retention is untested
**And** the screen distinguishes task completion, evidenced level and configured target.

**Given** a below-target objective or a new error after past success
**When** Emma starts recommended practice
**Then** the next item targets the remaining need within the current scope
**And** a withdrawn objective is excluded and no prior achievement is silently revoked.

_References — FR34–35, FR38 · ML7 · BR08 · DR27 · UX-DR44–45, 65, 121, 143, 216_

### Story 6.5: Return for a short delayed recall check

As a learner,
I want a fresh review in Today when it is due,
So that I can see what I remember after a break.

**Acceptance Criteria:**

**Given** an eligible objective and a configured two- or three-day pilot delay
**When** the clock crosses its due time
**Then** Today offers one fresh problem on that objective with no automatic mathematical help
**And** before it is due the review is absent and a caught-up state is distinct from a failed load.

**Given** Emma independently solves and explains the fresh problem
**When** the review is confirmed
**Then** record actual elapsed time and the early recall outcome once
**And** a missed check stays untested and an unsuccessful response returns the objective to practice.

**Given** an expired allowance, revoked source or duplicate scheduler run
**When** the queue refreshes
**Then** there is no duplicate or unauthorised activity and a time-blocked review waits for a permitted session
**And** the early check cannot substitute for the Level 5 seven-day check.

_References — FR37–38 · ML5 · SC06 · NFR21–24 · UX-DR9, 44, 78, 93, 101, 209, 216_

### Story 6.6: Demonstrate deep mastery after seven days

As a learner,
I want to explain a skill and apply it again after a delay,
So that my highest level reflects lasting understanding.

**Acceptance Criteria:**

**Given** Level 4 on a recorded date
**When** Emma completes an independent teach-back and five fresh delayed problems seven days after Level 4
**Then** at least four independent correct first responses plus the teach-back establish Level 5 Deep mastery
**And** three of five, an incomplete set or a missing teach-back leaves Level 4.

**Given** a seven-day check that was missed or completed late
**When** the history is displayed
**Then** a missed check remains untested and a later check shows its actual delay separately
**And** neither an early check nor a late result is counted in the day-seven metric.

**Given** a controlled history covering all levels
**When** the same rubric version is replayed twice
**Then** the highest demonstrated level and outstanding checks match the reviewed key on both runs
**And** ML1 accuracy, ML2 reasoning, ML3 transfer, ML4 independence, ML5 retention, ML6 consistency, ML7 coverage and ML8 correction remain separately inspectable.

_References — FR34–37 · ML1–6, ML8 · DR27 · NFR20, NFR22 · UX-DR9, 45, 78, 93, 121, 132_

### Story 6.7: Review progress without mistaking activity for mastery

As a learner,
I want a clear progress view for each objective,
So that I can explain what improved and what to try next.

**Acceptance Criteria:**

**Given** a mix of untested, assisted, achieved and review-due objectives
**When** Emma opens the five-level indicator
**Then** it labels demonstrated level, goal, latest result and missing evidence separately
**And** text and accessible labels distinguish the states without relying on colour, XP or completed exercise count.

**Given** Emma later misses a comparable question
**When** she reopens the objective
**Then** the earlier demonstrated level remains alongside the recent difficulty
**And** a scoped next practice action appears without a punitive message.

**Given** a parent deletes or expires supporting data
**When** the view and personalisation inputs refresh
**Then** removed evidence is no longer retrievable or reused and dependent displays are reconciled
**And** no stale value appears on another device or another child’s profile.

_References — FR34–38 · NFR13, NFR20, NFR25–26 · UX-DR45–46, 65, 110, 121, 132, 143, 216, 240_
