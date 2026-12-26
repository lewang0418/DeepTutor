# Epic 5 batch review

Draft for approval · [Requirements and approved stories](../epics.md) · [PRD](../prd.md) · [Architecture](../architecture.md) · [UX](../ux-design-specification.md)

## Epic 5: Adaptive Teaching and Mistake Recovery

Emma can recover from a mistake and try again independently. UJ05 builds on Epic 4. Extend the in-exercise help control and reuse the scope and provenance checks in deeptutor/learning/teaching.py. An observed difficulty is provisional. Reporting repeated patterns belongs to Epic 7.

**Shared acceptance conditions.** Apply the approved school access, retention, time and verified-source policies at every read, write, dispatch and replay. Use synthetic fixtures, controlled clocks and stubbed providers for automation. Introduce only records needed by each story. Verify affected migrations and rollback on isolated copies, regression-test existing functionality and check both layouts, themes, Finnish copy, touch and keyboard access. Record real pilot results separately.

### Story 5.1: Ask for a first hint without losing the question

As a learner,
I want a small clue when I am stuck,
So that I can still work out the answer myself.

**Acceptance Criteria:**

**Given** a Finnish question comparing ⅓ and ¼
**When** Emma requests Vihje before answering
**Then** the first prompt asks her to split equal-sized wholes into equal parts and compare one piece from each
**And** no final answer appears in either language, diagram labels or accessible descriptions.

**Given** a partially written answer
**When** Emma opens and dismisses help by touch or keyboard
**Then** the question and draft remain in place and focus returns to the trigger
**And** a displayed mathematical hint is associated with this exercise before grading.

**Given** English translation alone or a failed hint request
**When** Emma submits without receiving mathematical help
**Then** neither event is counted as a mathematical hint
**And** a replayed delivered hint is recorded only once.

_References — FR24, FR29 · DR12, DR22 · NFR18–20 · UX-DR7–8, 41, 62, 86, 97, 108, 122, 178, 201_

### Story 5.2: Clarify the reasoning behind an incorrect answer

As a learner,
I want to explain how I chose my answer,
So that the next step addresses my actual difficulty.

**Acceptance Criteria:**

**Given** Emma chooses ¼ without an explanation
**When** the response is checked
**Then** she is asked how she decided
**And** no misconception is attributed from the choice alone.

**Given** Emma says four is larger than three so a quarter must be larger
**When** her reasoning is compared with the reviewed key
**Then** the feedback addresses comparing denominators without considering equal wholes
**And** a different explanation does not automatically receive that classification.

**Given** ambiguous reasoning or a disabled history category
**When** the feedback service responds
**Then** it offers a neutral clarification or in-session prompt
**And** it neither diagnoses the child nor persists disallowed observations.

_References — FR29 · DR23 · NFR13, NFR20 · UX-DR8, 64, 76, 116–117, 129_

### Story 5.3: Change the explanation when words are insufficient

As a learner,
I want to see the idea explained another way,
So that I can connect the textbook to something familiar.

**Acceptance Criteria:**

**Given** a verbal clue has not resolved the difficulty
**When** Emma requests more help
**Then** she can compare equal paper strips in a diagram, count parts in smaller steps and inspect the assigned passage
**And** each of diagram, everyday example, passage and smaller step can be demonstrated without leaving the exercise.

**Given** a model of equal wholes
**When** Emma uses a screen reader or enlarges the display
**Then** an equivalent description communicates the partitioning without disclosing the answer
**And** a keyboard alternative is available for any draggable element.

**Given** an invalid diagram, an excluded passage or revoked provider permission
**When** the next explanation is requested
**Then** the unsafe or unauthorised content is withheld
**And** an available verified alternative or retry is offered without losing the draft or repeating the failed method automatically.

_References — FR24–25, FR31 · BR03 · DR08–15, DR18 · NFR16–19 · UX-DR41, 49, 87, 108, 130, 202, 242–244_

### Story 5.4: Correct a mistake and explain what changed

As a learner,
I want to revise my work after feedback,
So that I can show the difference between my first idea and my new reasoning.

**Acceptance Criteria:**

**Given** a permitted first attempt followed by a corrected comparison and explanation
**When** Emma submits the revision
**Then** the original, correction and explanation remain distinguishable under the applicable retention policy
**And** the correction is linked to the original and never becomes another independent first response.

**Given** a labelled error puzzle or an ordinary mistake
**When** Emma explains why the equal parts matter in words or a drawing
**Then** feedback identifies the specific improvement without blame or pressure
**And** an unsupported correction invites further reasoning without claiming success.

**Given** a lost correction acknowledgement
**When** the device repeats the same request
**Then** one correction is returned and no duplicate evidence is created
**And** a changed submission under the same ID is rejected.

_References — FR32 · BR02, BR07 · NFR13, NFR20, NFR22 · UX-DR64, 88–89, 116–117, 126, 129_

### Story 5.5: Try a fresh problem after assisted work

As a learner,
I want another chance without a prefilled hint,
So that I can show what I can do independently.

**Acceptance Criteria:**

**Given** a successful answer after mathematical help
**When** Emma continues
**Then** a fresh validated problem tests the same objective with a distinct problem identity and meaningfully varied quantities or context
**And** no mathematical support opens automatically and optional English remains available.

**Given** a fresh problem has been selected
**When** Emma reconnects before answering
**Then** the same pending problem and assistance state return
**And** no duplicate attempt or new opportunity is created by reconnection.

**Given** the time limit is reached or no validated variation exists
**When** the next task is requested
**Then** a hard stop saves the pending next step for a permitted session
**And** unavailable content leads to safe recovery without broadening the scope or counting a failure.

_References — FR33 · FR27, FR46 · NFR18, NFR20–24 · UX-DR8, 90, 109, 112, 122, 171_

### Story 5.6: Step down after two comparable errors and return after success

As a learner,
I want simpler practice when I repeatedly struggle,
So that I can build back up to the original challenge.

**Acceptance Criteria:**

**Given** two distinct comparable problems for the same objective and difficulty
**When** the first independent response on each is incorrect
**Then** the next problem is simpler and within the assigned objective
**And** one error, a duplicate, a correction, an assisted error or an unrelated problem cannot supply the second qualifying error.

**Given** an independent success between two comparable errors
**When** the later error occurs
**Then** the earlier sequence is broken
**And** translation alone does not disqualify an otherwise independent response.

**Given** simpler practice is active
**When** Emma succeeds with a hint and then independently on a new simpler item
**Then** the assisted success keeps her at the simpler level and the independent success returns her to a fresh original-difficulty problem
**And** the transition works in the current session even when persistent misconception history is disabled.

_References — FR30–31, FR33 · DR26 · NFR18, NFR22, NFR24 · UX-DR8, 90, 112, 119, 130 · ED08_
