# Epic 4 batch review

Draft for approval · [Inventory and approved stories](../epics.md) · [Pilot review protocol](../prd.md#pilot-review-protocol) · [Architecture](../architecture.md) · [UX](../ux-design-specification.md)

## Epic 4: Independent Interactive Learning

Emma can start from Today, work through a Finnish Grade 4 mathematics exercise, request English, show her reasoning, receive checked feedback and return to saved work. UJ04 covers FR21–23, FR26–28 and FR46.

**Delivery boundary.** Use authenticated learner accounts, verified pages and published assignments from Epics 1–3. Begin with a reviewed fixed exercise tied to a verified source. Add generated content only through validation. Provide a basic on-demand explanation in this epic. Epic 5 owns progressive hints, adaptive correction and fresh independent practice. Epic 6 owns academic mastery. Epic 8 owns XP and badges. Use attempt records and test consumers to verify evidence and duplicate prevention before those features exist.

**Shared acceptance conditions.** Check identity, current scope, verified revision and remaining time server-side before each protected operation and delivery. Keep student content out of logs, URLs and persistent browser storage. Apply AR03–14, NFR08–14, NFR17–26 and NFR28–30 to affected paths. Reuse shared clients, providers, generated contracts and the existing runtime. Test only the storage changes needed by each story, including upgrade and rollback on isolated copies. Use synthetic fixtures and provider stubs in automated tests. Record real-provider timings separately under the PRD’s WA15–19 protocol, using 20 trials per workload and the 19th sorted result. Never count simulated timings as real latency or use student content before the required checks and parental permissions.

### Story 4.1: Start one assigned exercise from Today

As a learner,
I want to open my current task in one action,
So that I can begin without an adult setting up the lesson.

**Acceptance Criteria:**

**Given** Emma has a published assignment with a reviewed Finnish exercise on a verified page and time remaining
**When** she selects Start on Today
**Then** one session opens with the subject, topic, printed page, child-readable objective, task count and one question
**And** the learner sees neither an empty chat prompt nor provider settings. Repeating Start returns the active session.

**Given** Emma opens the school workspace cold or selects an already loaded lesson
**When** the WA15 and WA16 benchmarks run
**Then** p95 time to usable controls is at most three seconds and loaded lesson navigation at most one second
**And** pending, unavailable, unassigned and completed states are distinguishable without losing workspace navigation.

**Given** the assignment has been narrowed, revoked or the daily stop has been reached
**When** Emma follows a saved lesson URL
**Then** only currently permitted activity can open
**And** a blocked request shows a safe next action without exposing old content or starting a new allowance.

_References — FR21 · NFR01–02, NFR24 · BR05 · UX-DR1–3, 7, 35–37, 46–47, 59, 74, 81–82, 94, 104–105, 137–138, 146–148, 155–164, 182, 208–209, 213_

### Story 4.2: Submit a typed or selected answer and see the result

As a learner,
I want to choose or enter a mathematical answer and check it,
So that I know whether I understood the question.

**Acceptance Criteria:**

**Given** a reviewed short-answer or choice item with a verified answer key
**When** Emma submits using Tarkista
**Then** the server checks the answer against the item’s accepted equivalents and displays local feedback within one second at p95
**And** the result identifies the item and records exactly one first response. For a quantity question that accepts equivalent fractions, 2/6 matches 1/3 and 1/4 does not.

**Given** an empty answer or a task requiring a missing explanation
**When** Emma tries to finish the task
**Then** the interface identifies the missing input and keeps her existing work
**And** it awards no independent reasoning credit for a correct selection alone.

**Given** a wrong response or a technical failure during checking
**When** feedback appears
**Then** a mathematical error receives a constructive next step and a service failure offers retry without marking the answer incorrect
**And** focus and text cues make both outcomes understandable without colour alone.

_References — FR23, FR28 · NFR03, NFR20, NFR22 · WA17 · UX-DR40, 42, 53, 58, 76, 84, 98, 116–117, 128–129, 133, 139–140, 145, 177, 181, 240, 246. Check existing numeric equivalence in deeptutor/learning/grading.py against the reviewed key._

### Story 4.3: Save work automatically and return to the same question

As a learner,
I want my answer to survive interruptions,
So that I can pick up where I stopped.

**Acceptance Criteria:**

**Given** an in-progress answer
**When** Emma edits it and the save succeeds
**Then** saving changes to saved only on server acknowledgement, within two seconds at p95 under WA19
**And** resuming after browser closure, server restart or a device switch restores the confirmed draft, exercise and earlier results without manual saving.

**Given** Emma has an unsent change when the connection drops
**When** she remains on the page and reconnects
**Then** the draft stays visible in memory, shows an unconfirmed state and can be saved after reauthorisation
**And** a late save from another device cannot silently overwrite a newer revision. Closing the page guarantees recovery only of confirmed work.

**Given** a previously saved exercise is no longer permitted
**When** Emma resumes
**Then** the client removes inaccessible state and reloads the authorised assignment
**And** stale drafts and results are not revealed even through browser history or account switching.

_References — FR21, FR46 · NFR05, NFR14, NFR21–24 · WA12, WA19, WA23–24 · UX-DR50, 60, 95, 106, 111, 171, 196, 198, 214, 260, 262_

### Story 4.4: Check the original textbook while answering

As a learner,
I want to look back at the printed material without leaving my exercise,
So that I can compare the problem with my textbook.

**Acceptance Criteria:**

**Given** an answer in progress for printed page 42 at PDF position 5
**When** Emma chooses Näytä kirja
**Then** the viewer opens the correct permitted original region and identifies its printed number
**And** closing the viewer restores the question, answer, selection and keyboard focus. Repeat against a verified photograph.

**Given** a neighbouring page or another section of the same page lies outside the assignment
**When** the viewer requests that material directly, from history or through search
**Then** no excluded text, image, thumbnail or unrestricted original is returned
**And** narrowing the scope during inspection removes inaccessible material without resetting the daily balance.

_References — FR21, FR23 · FR19–20 integration · NFR17–18 · SC10 · UX-DR38, 51, 83, 107, 109, 197, 203, 229–230, 248_

### Story 4.5: Read English alongside the Finnish question

As a learner,
I want an optional English translation that keeps the Finnish instructions visible,
So that a language difficulty does not prevent me from solving the mathematics myself.

**Acceptance Criteria:**

**Given** English is enabled and a reviewed bilingual exercise asks “Kumpi on suurempi, ⅓ vai ¼? Perustele.”
**When** Emma opens English before or during an attempt
**Then** “Which is larger, ⅓ or ¼? Explain your reasoning.” appears alongside the Finnish text with correct language markup
**And** toggling it preserves notation, source, answer and exercise position without revealing a solution.

**Given** two otherwise equal first responses, one with translation alone and one after a recorded mathematical explanation
**When** the attempt service classifies assistance
**Then** translation alone preserves mathematical independence and the explained response is assisted
**And** repeated translation toggles add no attempts, mastery or rewards. Use a recorded assistance fixture until Story 4.9.

**Given** English is disabled or external translation is unavailable or unapproved
**When** Emma opens the exercise or translation fails
**Then** the Finnish original remains usable and a disabled option cannot trigger a request
**And** no unapproved payload is dispatched. If an enabled translation cannot be provided, show an accessible retry or return action.

_References — FR22, FR27, FR46 · NFR10, NFR20, NFR23 · SC07, DR12, DR21 · UX-DR39, 61, 75, 85, 96, 114, 124, 150–151, 172, 179, 200, 245_

### Story 4.6: Write or draw mathematical reasoning

As a tablet learner,
I want to handwrite an answer or draw a model and edit it before submission,
So that I can explain a solution in a way that suits the task.

**Acceptance Criteria:**

**Given** a verified exercise accepts handwriting or a drawn explanation
**When** Emma writes a fraction with a stylus and draws equal strips with a finger on separate pilot items
**Then** each response can be reviewed, changed, undone, redone and submitted as a protected answer
**And** the submitted representation remains available for authorised review against the correct item.

**Given** typed text and strokes coexist in a draft
**When** Emma switches input modes, rotates the tablet, opens the source, toggles translation and resumes a confirmed save
**Then** both inputs remain intact with the same relative geometry
**And** the UI offers a keyboard-operable alternative when educationally equivalent. Any drag action has a non-drag alternative.

**Given** an ambiguous drawing or uncertain handwriting interpretation
**When** assessment cannot establish the intended meaning
**Then** the result remains unresolved and Emma can clarify it without losing her original
**And** no unsupported verdict or evidence is recorded. Any external interpretation requires current purpose-specific permission.

_References — FR23, FR28, FR46 · WA07, WA09, WA11 · BR03 · UX-DR40, 52–55, 57, 63, 89, 107, 113, 231, 244, 252–254_

### Story 4.7: Receive a checked Grade 4 exercise from assigned pages

As a learner,
I want new problems that use the material my parent selected,
So that I can practise the same idea in a different context.

**Acceptance Criteria:**

**Given** a verified fractions objective, approved processing and a reviewed source key
**When** the existing generation capability prepares a Finnish practice item through the shared turn service
**Then** the item uses only the permitted concept and source revision and has an independently checked solution, accepted equivalents and reasoning key
**And** the student sees an age-appropriate question and source reference without the hidden solution or internal model output.

**Given** test outputs with a wrong denominator, excluded source, unsupported claim, harmful content or ambiguous evidence
**When** validation runs before delivery or replay
**Then** each invalid item is withheld and no unsafe fragment reaches the learner
**And** at most one authorised regeneration is attempted per failed item. A second failure offers safe recovery without consuming an attempt.

**Given** the two reviewed pilot pages in both formats and an excluded neighbour
**When** the bilingual review set is checked against the PRD pilot protocol
**Then** all textbook references match, all applicable Grade 4 suitability checks pass, and there are zero incorrect solutions, unsafe disclosures or scope violations
**And** a reviewer records reasons for failures and a second reviewer resolves disputes before rerunning corrected cases.

_References — FR26, FR28 · NFR16–19 · SC09–10, DR08–11, DR13–15 · AR08 · UX-DR37, 51, 109, 118, 126, 173 · architecture AV03, AV09, AV15_

### Story 4.8: Explain a comparison and spot a mathematical mistake

As a learner,
I want my reasoning to count even when I use a drawing or different wording,
So that I can show why a fraction comparison works.

**Acceptance Criteria:**

**Given** an item comparing half of one loaf with a quarter of another whose sizes are unspecified
**When** Emma explains that the relative sizes of the loaves matter
**Then** an equivalent valid written explanation or drawing is accepted against the reasoning key
**And** a contradictory explanation containing matching keywords does not pass. Insufficient evidence stays unresolved.

**Given** a reviewed false comparison used in a correction exercise
**When** Emma sees the item and submits her correction
**Then** the false claim appears only inside a clearly labelled “Spot the mistake” task
**And** the verified solution and feedback show the correct comparison and assigned reference. The same false claim is blocked as ordinary teaching content.

**Given** an everyday comparison involving two equal paper strips
**When** Emma submits a model or explanation
**Then** the feedback distinguishes the selected answer from the reasoning she actually demonstrated
**And** no assessment relies solely on keyword overlap, an AI self-rating or the learner’s confidence.

_References — FR23, FR26, FR28 · NFR16–20 · BR02–04 · UX-DR42, 49, 77, 89, 131, 242–244. Later stories consume these results for correction and mastery._

### Story 4.9: Read a safe explanation in the exercise

As a learner,
I want to ask for a short explanation while keeping my work visible,
So that I can understand the assigned concept without opening a general chat.

**Acceptance Criteria:**

**Given** Emma requests help before answering
**When** she selects Vihje
**Then** the first approved portion asks her to reason about equal wholes without giving away the final answer in text, imagery or accessible descriptions
**And** the system records mathematical assistance separately from translation before a subsequent answer is classified.

**Given** an authorised multi-part explanation
**When** the existing turn runtime streams the response
**Then** the first independently validated explanation text appears before the last portion and within five seconds at p95 under WA18
**And** a loader does not count. Dependent fragments wait for validation. Raw model reasoning and internal tool events remain inaccessible.

**Given** a later fragment is unsafe or the assignment narrows mid-turn
**When** delivery or replay is attempted
**Then** the blocked material is withheld from both live and replayed views
**And** Emma retains permitted work and receives an understandable next action. Recheck the real assistance classification from Story 4.5.

_References — FR26–28 · FR24 integration · NFR04, NFR16–20 · WA18, WA22, DR22 · UX-DR7, 86, 97, 99, 108, 122, 149, 178, 201–202. Progressive coaching belongs to Epic 5._

### Story 4.10: Recover one confirmed result after a lost connection

As a learner,
I want to retry safely when checking an answer or requesting help fails,
So that I never lose a confirmed result or get counted twice.

**Acceptance Criteria:**

**Given** the server commits an attempt but its acknowledgement is lost
**When** the tablet retries with the original submission ID while another retry is in flight
**Then** the server returns the original authorised result or pending state and persists one attempt with one set of academic effects
**And** reusing the ID with different content produces a conflict. Recheck with actual mastery and reward consumers when implemented.

**Given** the browser disconnects during an explanation or assessment
**When** Emma reconnects or reopens the lesson after a server restart
**Then** the client reconciles pending submissions and subscribes from the confirmed replay cursor without restarting a turn solely due to disconnect
**And** earlier results, permitted drafts and consumed time survive. A revoked user receives no result or replay.

**Given** an AI or embedding provider times out or access is revoked before a retry
**When** Emma returns to the activity
**Then** the UI offers recovery for eligible failures and preserves saved work without registering a wrong answer
**And** an unapproved retry sends no student data. Uncertain provider effects are reconciled before redispatch.

_References — FR21, FR46 · NFR05, NFR10, NFR21–24, NFR28 · WA23–25, WA28 · API12–15 · UX-DR50, 111, 133, 168, 171, 214–215, 260, 262_

### Story 4.11: Finish an independent lesson and see what comes next

As a learner,
I want a clear end to my session with saved progress and remaining work,
So that I know what I completed and where to return.

**Acceptance Criteria:**

**Given** Emma finishes an exercise or reaches the daily limit
**When** the summary opens
**Then** it shows confirmed completed and remaining work, a specific truthful acknowledgement and the next permitted action
**And** it distinguishes completion from mastery. Strict mode allows only Finish at the limit, flexible mode allows voluntary continuation and limited extension enforces the configured maximum across devices.

**Given** the supported browser matrix and both workspace themes
**When** the lesson runs by touch alone on a tablet and through keyboard and screen-reader paths using equivalent inputs
**Then** the learner can start, answer, inspect the source, get help and finish with visible focus, accessible mathematics and status announcements
**And** at 200% enlargement and after rotation no required control or draft is lost. Verify both themes, reduced motion and contrast, and record applicable WCAG 2.2 AA results.

**Given** SC09–12 have passed on reviewed content and synthetic profiles
**When** the family observes three pilot sessions
**Then** record whether Emma completes at least two without parental teaching and whether English resolves a Finnish comprehension difficulty
**And** mark SC05 and SC07 passed only with those observed outcomes. Record the separate delayed recall check under Epic 6.

_References — FR21–23, FR26–28, FR46 · NFR24–26, NFR28 · SC05, SC07, SC12 · UX-DR43, 46–47, 66, 92, 100, 110, 112, 119, 134–135, 141–142, 150–154, 165–176, 206, 209, 223–250, 251, 254–257, 259_
