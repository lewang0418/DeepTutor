# Epic 8 batch review

Draft for approval · [Requirements and approved stories](../epics.md) · [PRD](../prd.md) · [Architecture](../architecture.md) · [UX](../ux-design-specification.md)

## Epic 8: Motivation and Meaningful Achievements

Emma receives truthful encouragement for demonstrated progress. UJ04–05 build on Epics 4–6 and work without Epic 7. Proposed pilot examples are a first independent success after assisted practice, an explained correction and successful delayed recall. Use a fixed test award to verify exact accounting without committing to an XP amount, ranking system or badge catalogue.

**Shared acceptance conditions.** Apply the approved school access, retention, time and verified-source policies at every read, write, dispatch and replay. Use synthetic fixtures, controlled clocks and stubbed providers for automation. Introduce only records needed by each story. Verify affected migrations and rollback on isolated copies, regression-test existing functionality and check both layouts, themes, Finnish copy, touch and keyboard access. Record real pilot results separately.

### Story 8.1: Earn XP once for a demonstrated improvement

As a learner,
I want my first independent success after supported practice to count once,
So that I can recognise my progress even when a connection fails.

**Acceptance Criteria:**

**Given** an assisted success followed by an independent correct solution on a distinct comparable problem
**When** the qualifying improvement is confirmed
**Then** the server records the agreed test XP increment once against that learner, objective, achievement and evidence
**And** a translated instruction alone preserves independence and elapsed screen time alone earns nothing.

**Given** two devices retry the same qualifying submission after a lost acknowledgement
**When** the result is reconciled and replayed
**Then** one attempt, one applicable mastery update and one XP award remain
**And** the balance matches the committed result after restart and no other account changes.

**Given** an unvalidated result, failed transaction or duplicate event
**When** the award path is exercised
**Then** no provisional or partial XP becomes visible
**And** a subsequent authorised retry can complete a valid transaction exactly once.

_References — FR39, FR42 · BR01 · NFR20–22 · WA25 · UX-DR65, 91, 110, 120, 131_

### Story 8.2: See why a badge was earned

As a learner,
I want each achievement to name something I did,
So that I can connect a badge to a skill I learned.

**Acceptance Criteria:**

**Given** a labelled error puzzle and a verified correction explaining equal wholes
**When** Emma opens Achievements
**Then** a badge for the explained correction names the objective and what changed in age-appropriate Finnish
**And** the label remains understandable without colour and is announced by a screen reader.

**Given** a correction without supporting reasoning or an unresolved assessment
**When** the same badge rule runs
**Then** no explained-correction badge is granted
**And** a later validated explanation can qualify and replaying its event does not duplicate the badge.

**Given** Emma and a sibling on a shared tablet
**When** the signed-in learner changes
**Then** only the current learner’s authorised achievements remain visible
**And** a copied badge URL cannot expose another learner’s record or source material.

_References — FR40, FR42 · BR02 · NFR08, NFR20, NFR22 · UX-DR48, 65, 91, 144, 240_

### Story 8.3: Celebrate learning without interrupting practice

As a learner,
I want brief feedback that describes what improved,
So that I can feel proud and decide whether to continue.

**Acceptance Criteria:**

**Given** an assisted success followed by an independent one on the same skill
**When** the second result is confirmed
**Then** the message identifies that Emma solved this problem without a mathematical hint
**And** it compares only her own attempts and makes no wider mastery claim.

**Given** a verified correction or delayed recall
**When** the matching acknowledgement appears
**Then** it names the correction or actual recall delay and is brief, non-blocking and available as text
**And** reduced motion suppresses decorative movement and replay does not repeat the celebration.

**Given** a time limit or a learner choosing Finish
**When** the summary appears
**Then** the acknowledgement never obscures the permitted exit or adds practice time
**And** no countdown, lost-reward warning or pressure to continue appears.

_References — FR41 · BR01, BR07 · DR24–25 · UX-DR66, 80, 91, 120, 123, 126, 131–135, 144, 174, 207, 241_

### Story 8.4: Keep rewards separate from mastery and attendance

As a learner,
I want to keep my achievements when I take a break,
So that I can return without a penalty.

**Acceptance Criteria:**

**Given** the same permitted evidence history with different test XP balances and badge sets
**When** the school rubric is replayed
**Then** the highest level, current evidence, outstanding checks and review schedule are identical
**And** editing the client display cannot write academic evidence or change server balances.

**Given** Emma finishes at a strict limit or misses a planned session
**When** she returns on a later day
**Then** her earned XP and badges are retained under the applicable data policy
**And** no streak penalty, competition, ranking or reward-recovery challenge appears.

**Given** a completed exercise that has no qualifying improvement
**When** the family compares completion, mastery and XP
**Then** the completion is recorded without manufacturing a reward or increasing the mastery level
**And** ordinary learning and voluntary return work even if the rewards view is unavailable.

_References — FR39–42 · DR24–26 · NFR20, NFR22, NFR24 · UX-DR80, 110, 119–121, 123_
