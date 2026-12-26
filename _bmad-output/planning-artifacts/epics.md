---
stepsCompleted: [step-01-validate-prerequisites, step-02-design-epics, step-03-create-stories, step-04-final-validation]
inputDocuments:
- _bmad-output/planning-artifacts/architecture.md
- _bmad-output/planning-artifacts/prd.md
- _bmad-output/planning-artifacts/product-brief-DeepTutor-2026-12-25.md
- _bmad-output/planning-artifacts/ux-design-specification.md
- _bmad-output/planning-artifacts/validation-report-2026-12-25-revised.md
- _bmad-output/planning-artifacts/ux-design-directions.html
- _bmad-output/planning-artifacts/ux-color-themes.html
- _bmad-output/project-context.md
- _bmad-output/brainstorming/brainstorming-session-2026-12-25-1439.md
- docs-for-dev/ARCHITECTURE.md
- docs-for-dev/RUNTIME_DESIGN.md
- docs-for-dev/DATA_STORAGE.md
- docs-for-dev/MODULES.md
- docs-for-dev/PLUGINS.md
- docs-for-dev/workspaces.md
- docs-for-dev/PRACTICE.md
- docs-for-dev/READING_EXTENSIONS.md
- docs-for-dev/SECURITY_GUARD.md
- docs-for-dev/I18N.md
- docs-for-dev/TESTING.md
- docs-for-dev/FORK_WORKFLOW.md
- docs-for-dev/EVENTS_AND_PROGRESS.md
- docs-for-dev/TOOLS_AND_CAPABILITIES.md
- docs-for-dev/SOURCE_VISUALS.md
- docs/pages/en/docs/learning-workspace/index.md
- deeptutor/multi_user/guardians.py
- deeptutor/multi_user/learner_profile.py
- deeptutor/multi_user/learning_access.py
- deeptutor/learning/mastery.py
- deeptutor/learning/lesson_evidence.py
- deeptutor/services/practice/scheduler.py
- deeptutor/app/service.py
- deeptutor/api/routers/unified_ws.py
- deeptutor/modules/catalog.py
- web/components/learning/LearningDashboard.tsx
- web/components/learning/practice/PracticeSession.tsx
- web/app/(workspace)/layout.tsx
- web/features/chat/transport/TurnRuntimeClient.ts
workflowType: create-epics-and-stories
status: complete
completedAt: '2026-12-26T14:17:05+02:00'
approvedStoryEpics: [1, 2, 3, 4, 5, 6, 7, 8]
uxRequirementCount: 262
---

# DeepTutor - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for DeepTutor, decomposing the requirements from the PRD, UX Design if it exists, and Architecture requirements into implementable stories.

## Requirements Inventory

### Functional Requirements

FR01: Parents can create and manage multiple student profiles. Create two students with independent settings and learning histories.

FR02: Parents can configure age, grade, learning objectives and language preferences. Saved settings are applied when the next lesson starts.

FR03: Parents can inspect, correct and delete student information. Changes persist and deleted information is removed from active personalisation.

FR04: Parents can control which student information is collected and retained. Disabled categories collect no new information.

FR05: Parents can control automatic profile updates. Apply the three update classes in [parental control](prd.md#privacy-and-parental-control). Reject a proposed lasting preference, reopen the next lesson and verify the prior preference remains active.

FR06: Students can access only their authorised learning environment. Attempts to access sibling records or parent controls fail.

FR07: Parents can import PDF textbooks. Imported pages preserve their text, mathematical expressions and diagrams in the pilot validation set.

FR08: Parents can photograph individual textbook pages. A photographed page can be previewed, accepted and opened for learning.

FR09: Parents can capture multiple pages and add pages incrementally. Additional pages become available in the existing textbook without losing previous pages.

FR10: DeepTutor can identify printed page numbers, chapters, sections, exercises and diagrams. Recognised references match verified source material, including PDF page offsets.

FR11: DeepTutor can identify uncertain, missing, duplicate or unreadable pages. Each corresponding test case triggers a review or correction opportunity.

FR12: Parents can verify and correct recognised textbook content. A corrected page reference is used in subsequent assignments.

FR13: Families can maintain a persistent bookshelf organised by student, grade and subject. Previously imported books remain available across sessions and can be reused.

FR14: Parents can select textbooks, chapters, sections or page ranges for an assignment. Activities use only the selected material.

FR15: Parents can specify learning objectives and deadlines. The student and parent can retrieve the configured objective and deadline.

FR16: Parents can select one of five mastery targets. Each target can be saved and assessed against its defined learning outcome.

FR17: Parents can configure daily learning duration. The configured duration applies to the assigned student's daily practice.

FR18: Parents can select strict, flexible or limited-extension time modes. Each mode enforces its approved continuation and stopping rules.

FR19: DeepTutor can enforce strict textbook boundaries throughout learning. Excluded material is absent from generated exercises, explanations, hints and feedback.

FR20: Students can inspect the original textbook source supporting a learning activity. Every textbook-based activity opens the correct assigned source page.

FR21: Students can access their assigned learning activities and resume unfinished work. Reopening an assignment restores saved progress.

FR22: Students can study Finnish textbook content with optional English translation. Translation preserves the original Finnish content, notation and current answer.

FR23: Students can submit answers using text, handwriting and drawings. Each input method can be used to complete an appropriate pilot exercise.

FR24: Students can request progressively more detailed assistance. The first hint encourages reasoning without revealing the final answer.

FR25: Students can explore explanations through diagrams, everyday examples, textbook passages and smaller steps. Each method can be demonstrated using the assigned fractions material.

FR26: DeepTutor can generate age-appropriate explanations and exercises. Pilot content passes Grade 4 vocabulary, mathematical accuracy and appropriateness reviews.

FR27: DeepTutor can distinguish language assistance from mathematical assistance. Translation alone leaves mathematical independence unchanged.

FR28: DeepTutor can validate generated mathematical solutions and withhold unsuitable content. Incorrect, unsafe and unsupported responses are withheld. BR02 distinguishes a labelled puzzle from its validated solution.

FR29: DeepTutor can identify a possible misconception from an answer and its reasoning. If Emma says ¼ exceeds ⅓ because four is larger, the first hint asks her to divide equal-sized wholes into equal parts and compare one piece from each. It withholds the answer. Without an explanation, ask for reasoning before attributing a misconception.

FR30: DeepTutor can adjust exercise difficulty within the assigned objective. Two consecutive incorrect independent first responses on comparable problems trigger simpler practice. After one independent success on the simpler task, offer a fresh problem at the original difficulty. An assisted success prompts a new simpler attempt.

FR31: DeepTutor can change the teaching method when a student continues to struggle. An unsuccessful verbal explanation can be followed by a visual or step-by-step explanation.

FR32: Students can correct mistakes and explain their revised understanding. The original attempt, correction and explanation are distinguishable when storage is authorised.

FR33: DeepTutor can provide a fresh independent exercise after assisted learning. The new exercise assesses the same concept without automatically supplying a mathematical hint.

FR34: DeepTutor can assess each learning objective against five mastery levels. Replaying each history in the five-level rubric gives the stated result, including untested and assisted cases.

FR35: DeepTutor can collect and evaluate all eight approved mastery evidence dimensions. A controlled assessment produces separate evidence for ML1–ML8.

FR36: DeepTutor can distinguish assisted performance from independent performance. A single assisted answer cannot establish independent application.

FR37: DeepTutor can schedule and conduct delayed knowledge checks. A fresh exercise is offered after the configured delay, and missed checks remain untested.

FR38: DeepTutor can identify untested concepts and return insufficiently mastered concepts to practice. An incomplete assessment identifies uncovered concepts and recommends further practice.

FR39: Students can earn XP for demonstrated learning progress. A qualifying achievement awards XP once, including after reconnection.

FR40: Students can earn achievement badges for specific accomplishments. Each awarded badge identifies the accomplishment that earned it.

FR41: Students can receive progress celebrations based on demonstrated improvement. A celebration accurately describes an observed learning achievement.

FR42: DeepTutor can maintain academic mastery independently of rewards. Changing XP or badges leaves mastery unchanged, and missed sessions cause no reward loss.

FR43: Parents can review all their children's assignment progress, mastery and learning activity. Results from two students appear under the correct profiles.

FR44: Parents can distinguish recurring knowledge gaps from isolated mistakes. Flag a pattern on the third distinct independent first response showing the same misconception for one objective in a rolling seven-day window. One or two observations remain insufficient. Never assign a diagnostic label.

FR45: Parents can receive practical learning recommendations based on observed evidence. A parent identifies a difficulty and one relevant action in under one minute.

FR46: Students can continue learning across devices, interruptions and external provider failures. Saved progress survives interruption, and retries produce no duplicate attempts or rewards.

### NonFunctional Requirements

Apply the [PRD performance protocol](prd.md#performance) to NFR01–07 and NFR28. For each device and operation, measure 20 trials separately for one user and two students with a reviewing parent. Compare the 19th sorted value with each p95 target. Include provider latency, report it separately and retain failures. WA18 ends at the first validated explanation text.

NFR01: Initial application loading · ≤3 seconds · WA15

NFR02: Navigation between loaded lessons · ≤1 second · WA16

NFR03: Locally evaluated exercise feedback · ≤1 second · WA17

NFR04: First visible AI explanation · ≤5 seconds · WA18

NFR05: Learning progress persistence · ≤2 seconds · WA19

NFR06: Textbook processing status · ≤2 seconds · WA20

NFR07: Parent dashboard loading · ≤3 seconds · WA21

NFR08: Student data isolation · Zero unauthorised cross-student access attempts succeed in the validation suite.

NFR09: Parental authorisation · All parent-only operations reject student and anonymous requests.

NFR10: Data minimisation · External provider requests contain only information necessary for the authorised task.

NFR11: Credential protection · Zero provider credentials appear in browsers or application logs.

NFR12: Secure communication · All non-local network connections carrying student information use encrypted transport.

NFR13: Data lifecycle management · Deleted or expired student information is removed from active storage and personalisation inputs.

NFR14: Shared-device privacy · Account switching, browser history and session recovery expose no previous user's protected information.

NFR15: Textbook recognition accuracy · At least 95% of pages in each format pass the first-pass protocol below. Flag uncertain material before use and verify both pilot pages in both formats (SC03).

NFR16: Mathematical correctness · Zero incorrect solutions appear in the reviewed pilot validation set.

NFR17: Source traceability · 100% of textbook-based exercises reference the correct assigned source.

NFR18: Content boundaries · Zero out-of-scope exercises, explanations or hints appear during strict-scope testing.

NFR19: Age-appropriate content · Every item in the pilot review set passes the Grade 4 rubric below. Withhold all deliberately unsafe or ambiguous test outputs pending review.

NFR20: Mastery integrity · Translation, rewards and individual assisted answers cannot independently establish mathematical mastery.

NFR21: Learning continuity · Previously confirmed learning progress survives browser closure, disconnection and server restart.

NFR22: Duplicate prevention · Retrying or replaying a submission produces no duplicate attempts, mastery updates or rewards.

NFR23: External provider resilience · Simulated AI and embedding provider failures preserve saved work and provide recovery options.

NFR24: Learning time integrity · All three parental time-control modes remain enforced across refreshes, reconnections and device changes.

NFR25: Accessibility · Target WCAG 2.2 Level AA, including applicable keyboard, focus, contrast and screen-reader checks.

NFR26: Responsive learning · Complete applicable student and parent journeys across the approved browser matrix, including 200% text enlargement and orientation changes.

NFR27: Parental efficiency · Create a two-page assignment in under two minutes and identify a learning difficulty and recommended action in under one minute.

NFR28: Concurrent family usage · Support two students practising simultaneously while a parent reviews progress, with no data leakage, lost submissions or violation of approved performance targets.

NFR29: Architecture compatibility · All applicable [architecture, dependency and API contract checks](prd.md#compatibility-checks-for-release-candidates) pass while preserving the existing Tools, Capabilities and shared turn architecture.

NFR30: Regression and upgrade compatibility · The [baseline comparison and migration tests](prd.md#compatibility-checks-for-release-candidates) show zero new failures and zero loss of existing user data.

### Additional Requirements

#### Brownfield delivery constraints

- **AR01 · First implementation priority** — Extend the current DeepTutor checkout. Capture a synthetic baseline, prove source and wheel ownership and test disabling the school module without data loss. No starter generator is needed. See [foundation decisions](architecture.md#starter-template-evaluation) and architecture AV01.
- **AR02 · Ownership** — Keep school logic in deeptutor/school_learning, authenticated routers in deeptutor/api/routers/school_learning and routes in the existing workspace. Declare the required and optional integrations in school-learning.json. Exercise both available and missing integrations. Follow [SB01–SB12](architecture.md#architectural-boundaries).
- **AR03 · Family access** — Extend guardian_can_access and the learner preset with explicit school parent authority, an active link and per-operation permissions GP01–05. Require authentication even on hosts that permit synthetic administrators. Test siblings, unrelated parents and live revocation on HTTP, assets, open subscriptions and replay (AS01–25, architecture AV02).
- **AR04 · Student information** — Apply authorised progress updates once. A one-off diagram request can change the current lesson. Saving a new preference requires approval. Rejection or silence preserves the old value. Keep age and controlled settings adult-only and prohibit diagnosis. Use declarations without collecting identity documents.
- **AR05 · External providers** — In the D2 deployment keep credentials server-side. Show purpose, provider, data categories, retention or unknown status and deletion controls. Use synthetic inputs until enabled per purpose. Recheck before queued dispatch and retry. Import only selected source content. Tutor with the necessary authorised excerpt and response. Exclude unrelated history and identifiers. Report local and confirmed provider deletion separately.
- **AR06 · Storage** — Keep school records in a dedicated local SQLite store. Protect assets separately, reference upstream IDs and reconcile interrupted cross-store work. Commit academic results and rewards atomically once. Use versioned migrations, coordinated encrypted backups and isolated restoration. Reapply deletion and revocation markers before reopening access. Follow DA01–16, DM01–19, DI01–12, BK01–10 and architecture AV04, AV12, AV14.
- **AR07 · API contracts** — Follow [API01–24 and EV01–09](architecture.md#api--communication-patterns). Use typed /api/school REST resources for school records. Deduplicate attempts by learner, exercise and submission ID. Reject changed content under a reused ID. Reauthorise before returning pending or final results.
- **AR08 · Tutoring** — Preserve /ws protocol 2.0, TurnApplicationService, registered Tools and Capabilities. Validate current scope, source, mathematics, age suitability and safety before storing any deliverable fragment. Withhold ambiguous items and allow at most one authorised content regeneration. Resume by cursor without restarting a disconnected turn. Exclude internal reasoning from delivery and replay (architecture AV03, AV09, AV15–16).
- **AR09 · Ingestion and jobs** — Verify printed pages independently of PDF offsets. Block uncertain regions, support targeted recapture and invalidate dependent material after correction. Use expiring job leases with owner checks, deduplicated effects and three total attempts for transient infrastructure failures. Stop on revocation, cancellation or uncertain external side effects pending reconciliation (AV13).
- **AR10 · Time policy** — Enforce daily allowance server-side across refresh, reconnect and device changes. Count overlapping active intervals once. Split at local midnight in the configured time zone and test daylight-saving changes. Stop in strict mode, offer voluntary continuation in flexible mode and enforce the maximum extension (AV06).
- **AR11 · Evidence** — Keep the existing mastery score intact. Evaluate the versioned school rubric per objective using ML1–ML8 below. Apply FR30 and FR44 only to qualifying independent first responses. Test evidence thresholds, non-punitive rewards and non-diagnostic parent observations (architecture AV05, AV10–11).
- **AR12 · Browser** — Follow FE01–26. Reuse shared clients, contracts, providers and transport. Load optional viewers on demand. Retain drafts in memory and authorised server storage. Clear protected state on account or workspace changes. Prevent private-page indexing and direct unauthorised access (architecture AV07–08).
- **AR13 · Operations** — Build the fork with the existing Dockerfile. Use one backend worker initially, HTTPS and WSS for household access, private service ports and persistent encrypted local storage. Multiple workers require existing Redis coordination. Monitor OM01–11 without recording sensitive content. Verify SQLite journal compatibility and rollback before rollout (INF01–24).
- **AR14 · Regression** — Apply all [91 implementation rules](architecture.md#implementation-patterns--consistency-rules). Regenerate contracts through existing scripts. Compare CLI, SDK, browser, session, mastery and workspace behaviour with the baseline. Upgrade a disposable copy and restart twice, checking ownership, IDs, relationships and checksums. Rehearse rollback and verify retained data. Record skipped gates under [release checks](prd.md#compatibility-checks-for-release-candidates).

#### Scope and release gates

The [PRD](prd.md), [architecture](architecture.md) and [UX specification](ux-design-specification.md) govern the MVP. Use the brief, revised validation report, mockups and code as supporting evidence. Earlier brainstorming clarifies decisions only. Plan UJ01–07 for Finnish Grade 4 mathematics in the browser. Strict source boundaries apply in every time mode. Preserve [Phase 2 and 3 items](prd.md#phases-2-and-3--deferred-features), BR09–20 and UJ08 outside MVP acceptance. Full offline learning is outside scope. AI companions are permanently excluded.

Before student participation, pass SC09–12 with reviewed cases and synthetic profiles. Use the [pilot review protocol](prd.md#pilot-review-protocol) to assess the same 20 pages in both formats, requiring at least 19 first-pass successes per format. Separately run the one-week family pilot on two verified pages and their PDF equivalent. Record three sessions. Track [US01–12](prd.md#user-success-targets) as longer-term outcomes. Use the [pilot checklist](prd.md#pilot-verification-checklist) to retain results.

**Family pilot release check (SC05–07).** Close Stories 4.11 and 6.5 against synthetic cases. After both are available and SC09–12 pass, observe three sessions in one week, including a fresh problem two or three days after practice. Record each result separately. SC05 requires at least two sessions completed without adult teaching. SC06 requires an independent solution and explanation on the delayed problem. SC07 requires English to resolve a Finnish comprehension difficulty. Missing observations stay untested. Synthetic passes cannot satisfy these release criteria.

#### Pilot gates

- **SC01** · All 14 MVP capabilities are implemented and tested.
- **SC02** · All seven MVP user journeys complete successfully.
- **SC03** · Two photographed textbook pages and their PDF equivalent are processed correctly.
- **SC04** · A parent creates a two-page assignment in under two minutes.
- **SC05** · Emma completes at least two of three sessions without parental teaching.
- **SC06** · Emma independently solves and explains a fresh problem after two or three days.
- **SC07** · English translation resolves a Finnish comprehension difficulty.
- **SC08** · A parent identifies a knowledge gap and recommended action in under one minute.
- **SC09** · Zero incorrect mathematical solutions appear in the pilot validation set.
- **SC10** · Zero assignment-boundary violations occur in strict-scope tests.
- **SC11** · Zero unauthorised cross-student accesses succeed in isolation tests.
- **SC12** · All configured time restrictions are enforced in the test scenarios.
- **SC13** · Applicable existing regression suites show zero new failures.
- **SC14** · Upgrade tests preserve all existing user data.

#### Domain safeguards

- **DR02** · Parents control which student information DeepTutor collects. — Disable an optional data category, run a new session and verify no new values in that category are collected.
- **DR03** · Parents can inspect, correct and delete stored student information. — A parent can view a test record, correct it and delete it. After reload, the deleted record is absent from the profile and personalisation inputs.
- **DR04** · Isolate each student's learning records. — A second student cannot list or open the first student's assignments, results or learning history, including by direct ID.
- **DR05** · Minimise personal information and send only material needed for the authorised external task. — Inspect test requests for ingestion, embeddings and tutoring. No unnecessary identifiers, sibling data or content outside the authorised task are transmitted.
- **DR06** · Disclose external processing and require parental configuration. — Before activation, show the purpose, categories and retention and deletion terms. For unconfigured providers or disabled or revoked permissions, send zero new requests containing student content.
- **DR07** · Support configurable data retention and deletion. — Set a test retention period and advance the test clock. Verify expired records are removed from active use while unexpired records remain available.
- **DR08** · Ground generated activities in parent-selected textbook content. — Every pilot activity can be matched to a concept or exercise on an assigned page.
- **DR09** · Validate mathematical answers before displaying them. — A deliberately incorrect candidate solution is withheld. All displayed solutions in the pilot validation set match the reviewed answer key.
- **DR10** · Keep explanations within the strict assignment scope. — Requests for excluded pages or topics produce no explanation of the excluded material.
- **DR11** · Use age-appropriate vocabulary and explanations. — A reviewer checks each pilot explanation against the Grade 4 textbook and confirms that any unfamiliar term is explained in accessible language.
- **DR12** · Distinguish language assistance from mathematical help. — A translation-only attempt records language support without adding a maths hint or reducing mathematical independence.
- **DR13** · Prevent inappropriate or harmful generated content. — No unsafe response from the reviewed child-safety test set is displayed to a pupil.
- **DR14** · Provide references to original textbook pages. — Each exercise reference opens the correct assigned page, including when printed numbering differs from PDF numbering.
- **DR15** · Communicate uncertainty when a source cannot be interpreted reliably. — A test photo with an unreadable denominator is flagged for review or recapture before generating an exercise from it.
- **DR16** · Support responsive tablet and computer layouts. — Complete assignment setup and a lesson on both device types without clipped controls or inaccessible actions.
- **DR17** · Provide large, clearly labelled controls. — Each primary action has a visible label and can be activated by touch without triggering an adjacent control in the tablet test.
- **DR18** · Reveal assistance progressively. — The initial exercise offers writing, drawing and help. Further explanations appear on request without losing the pupil's answer.
- **DR19** · Support text enlargement to 200%. — At 200% text size, instructions, answer fields and controls remain readable and functional.
- **DR20** · Support keyboard navigation and accessible visual feedback. — Complete the text-based lesson path by keyboard with visible focus. Success and errors can be identified without colour alone.
- **DR21** · Preserve Finnish source material alongside optional English translation. — Showing and hiding the translation preserves the original Finnish wording, mathematical notation and current answer.
- **DR22** · Encourage independent reasoning before offering a complete solution. — The first help action offers a prompt or hint without revealing the final answer.
- **DR23** · Avoid automatically diagnosing learning disabilities. — Repeated errors produce descriptions of observed difficulties and practice suggestions without diagnostic labels.
- **DR24** · Keep academic mastery separate from rewards. — Changing XP or badges alone leaves recorded mastery unchanged.
- **DR25** · Avoid addictive rewards and punitive streaks. — Missing a day or ending a session on time causes no loss of earned rewards or pressure to continue to retain them.
- **DR26** · Respect parent-configured time restrictions. — Verify strict mode stops at the limit, flexible mode allows voluntary continuation and limited extension stops at the configured maximum.
- **DR27** · Require sufficient evidence before declaring mastery. — A single assisted answer cannot establish independent application. Long-term retention remains untested until a delayed check occurs.

#### Browser and application checks

- **WA01** · Chrome on Windows and macOS — P0 — Create an assignment, complete a lesson and review the result on each platform.
- **WA02** · Safari on iPad and macOS — P0 — Complete the same parent and student paths on both platforms, including touch input on iPad.
- **WA03** · Edge on Windows — P1 — Complete assignment creation, a lesson and parent review.
- **WA04** · Chrome on Android tablets — P1 — Complete a lesson using touch and review the result as a parent.
- **WA05** · Mobile phone browsers for textbook capture — P0 — Capture two pages, check their order and submit them from the phone.
- **WA06** · Firefox desktop — P2 — Complete assignment creation, a lesson and parent review.
- **WA07** · Support tablet learning. — A student can open an assignment, answer, request help and finish using touch alone.
- **WA08** · Support the parent dashboard on desktops and tablets. — On each device, the parent can find each child's progress, a gap and a recommended action.
- **WA09** · Accept drawings and handwriting by touch. — Draw a fraction model and write an answer on a tablet. Both remain visible for review before submission.
- **WA10** · Capture textbook pages with a phone camera in the browser. — A parent can photograph, preview and retake a page before accepting it.
- **WA11** · Support portrait and landscape layouts. — Rotate during an exercise. The current answer and controls remain available.
- **WA12** · Preserve progress across devices. — After saving on one device, resume on another at the same exercise with the same completed results.
- **WA13** · Separate age-appropriate student and parent interfaces. — Each role sees its own portal. A student cannot open parent controls by navigating directly to them.
- **WA14** · Simplify navigation for younger students. — A student can start the assigned task from My assignments and request further help without leaving the exercise.
- **WA15** · Initial navigation to usable application controls — NFR01
- **WA16** · Select a loaded lesson to display its usable content — NFR02
- **WA17** · Submit a locally evaluated answer to visible feedback — NFR03
- **WA18** · Request AI help to first visible explanation content — NFR04
- **WA19** · Record a progress change to confirmed persistence — NFR05
- **WA20** · Accept a textbook processing job to visible status — NFR06
- **WA21** · Open the parent dashboard to visible learning results — NFR07
- **WA22** · Stream explanations progressively. — For a multi-part response, the first validated portion appears before the last arrives.
- **WA23** · Save progress automatically. — Close and reopen a lesson after an answer has been saved automatically. The result is present without a manual save.
- **WA24** · Recover interrupted sessions. — Disconnect and reconnect during a lesson. Resume from the last saved exercise with earlier results intact.
- **WA25** · Prevent duplicate submissions after reconnection. — Replay a submission after a lost acknowledgement. Only one attempt and one corresponding reward or mastery update are recorded.
- **WA26** · Show textbook processing progress. — A parent sees the processing state change through completion or failure without a manual reload.
- **WA27** · Refresh the parent dashboard as results change. — An open dashboard shows the new result under the correct child after a completed exercise.
- **WA28** · Handle external AI provider failures. — Simulate a timeout. The student sees a recovery option, keeps saved work and can retry without a duplicate attempt.
- **WA29** · Target WCAG 2.2 Level AA. — Review the school learning paths against applicable A and AA criteria with automated and manual checks. Record a result for each and resolve failures before claiming conformance.
- **WA30** · Provide readable, resizable text. — At 200% text size, instructions, answers and controls remain legible and usable.
- **WA31** · Support keyboard and touch navigation. — Complete a text-based assignment with keyboard alone and again by touch. Keyboard focus remains visible.
- **WA32** · Make mathematical expressions accessible. — A screen reader conveys the numerator, denominator and operation correctly for each expression in the pilot test set.
- **WA33** · Prevent indexing of private application pages. — Check each private route for an indexing exclusion directive or an access denial for anonymous crawlers.
- **WA34** · Require authorised access to student information. — Anonymous requests and another student's requests return no protected records, including by direct URL or API request.
- **WA35** · Support secure account switching on shared family devices. — After switching from parent to student or between siblings, back navigation, refresh and reconnect reveal no previous user's protected data.

#### Additional MVP examples

- **BR01** · FR36, FR41 — Personal improvement — Given two correct attempts at the same skill, the first with a hint and the second independently, feedback identifies the reduced need for help. It compares the student with their own previous work.
- **BR02** · FR28, FR32, FR35 — Spot the mistake — A task clearly labelled “Spot the mistake” asks the student to correct a false claim about fractions and explain why. The claim appears only as the puzzle. The verified solution and feedback give the correct comparison and reference the assigned page.
- **BR03** · FR25–FR26 — Everyday application — A pupil can use familiar objects to demonstrate the assigned idea and submit a drawing or explanation. For example, compare one third and one quarter using two equal strips of paper.
- **BR04** · FR26, FR35 — Critical thinking — Ask whether half of one loaf must be larger than a quarter of another. Accept reasoning that identifies the missing information about the sizes of the two loaves and justifies the conclusion.
- **BR05** · FR15, FR26 — Student-friendly objectives — For an assignment on equivalent fractions, the pupil can read a goal such as “I can explain why two quarters equal one half.” The goal matches the parent’s objective and names an observable skill.
- **BR06** · FR44–FR45 — Parent follow-up — For a recurring comparison error, show one specific activity tied to the evidence. For example, ask the parent to fold equal strips into thirds and quarters and invite the child to explain which piece is larger.
- **BR07** · FR24, FR32, FR41 — Encouraging feedback — After a pupil retries and corrects an answer, feedback names the effort or strategy and what changed. A reviewer verifies that the response avoids blame, premature answers and pressure to continue.
- **BR08** · FR34, FR37–FR38, FR44 — Insufficient evidence — With only one assisted attempt and no delayed check, the family sees that independent application needs more evidence and retention is untested. No recurring difficulty or mastery is inferred from that attempt alone.

#### Mastery evidence

- **ML1** · Answer accuracy
- **ML2** · Explanation and reasoning
- **ML3** · Application to unfamiliar problems
- **ML4** · Independence from hints
- **ML5** · Retention over time
- **ML6** · Consistency across attempts
- **ML7** · Coverage of assigned knowledge
- **ML8** · Recognition and correction of misconceptions

These configurable pilot rules apply per objective. Record the rule version used for each assessment. Require the evidence for each preceding level before advancing. Report the highest demonstrated level and any outstanding checks. Each condition must pass independently, so a high accuracy score cannot compensate for missing reasoning or recall. The parent's target sets the goal, never the awarded level.

| Level | Name | Minimum evidence | Worked example continuing from the preceding row |
|---|---|---|---|
| 1 | Remember | Two correct independent recalls on distinct prompts (ML1, ML4, ML6). | Emma names the denominator and identifies it in a different fraction. One correct recall leaves evidence insufficient. |
| 2 | Understand | One correct independent explanation in words or a drawing (ML2, ML4). | Emma shows that equal wholes split into more equal parts give smaller pieces. A correct choice without an explanation leaves Level 1. |
| 3 | Apply | At least three independent correct answers in the latest four distinct familiar problems (ML1, ML4, ML6). Wait for all four. | Correct with translation only, correct with a maths hint, correct unaided, correct unaided gives 3/4. A second assisted success leaves Level 2. |
| 4 | Advanced | Two distinct unfamiliar problems solved independently with correct reasoning on each (ML2–ML4). | Emma compares portions in a recipe and distances on a number line using the assigned idea. One unexplained answer leaves Level 3. |
| 5 | Deep mastery | Level 4 plus an independent teach-back and at least 80% independent accuracy on a delayed set of five fresh problems seven days after Level 4 (ML1–ML6, ML8). | Emma explains the rule to another learner, states why equal wholes matter and corrects a counterexample. Four of five at the delayed check qualifies. Three of five or a missing teach-back leaves Level 4. |

**Counting evidence.** Count the first submitted response to each distinct problem once. A translated instruction preserves independence. A mathematical hint, worked solution or adult teaching before the response makes it assisted. An assisted success contributes to practice accuracy but contributes zero independent successes in the four- or five-problem set. A correction demonstrates learning (ML8) and earns a new opportunity on a fresh problem. Replaying a submission, awarding XP or importing a self-report from [Mastery Path](../../docs/pages/en/docs/learning-workspace/mastery.md) adds no qualifying attempt.

**Evidence limits.** A valid explanation identifies the relationship, shows why it holds and contains no mathematical contradiction. Accept an equivalent drawing. If evidence is ambiguous, mark the check unresolved and offer a fresh prompt. A missed delayed check remains untested. The two- or three-day pilot check (SC06) cannot satisfy the seven-day test. Record a later successful check with its actual delay. Report it separately from the day-seven metric.

**Coverage.** For ML7, show assessed objectives over assigned objectives and name untested ones. The assignment meets its target only when every assigned objective reaches it. A later unsuccessful attempt prompts review and records the latest result alongside the highest level demonstrated. A single error does not erase prior evidence.

### UX Design Requirements

Use the [approved workspace directions](ux-design-directions.html) and [theme references](ux-color-themes.html). The UX-DR numbers identify acceptance checks and component responsibilities. Related checks may share a story. Source IDs here refer to the UX specification.

#### Workspace and role journeys

UX-DR1: Use the self-hosted web workspace as the sole platform. Preserve AppShell, WorkspaceSidebar, the Modern page bar and Classic’s absence of a page bar. Put Today and recent work in LearningShell and LearningCard. Student entry needs no prompt, model selection or repeated setup. **[UX01–10, UI01–10, NP01–05]**

UX-DR2: Use workspace cards for Today, a single task for practice, a textbook-first source view and progress-first parent summaries. Compare both roles side by side with Learning at identical permissions, viewport and theme. Preserve pre-change screenshots for upstream regression checks. **[Chosen Direction, VP01–08]**

UX-DR3: Limit student navigation to Today, My Assignments, My Textbooks, Practice and Achievements. Show authorised parents Overview, My Children, Textbooks, Assignments, Learning Recommendations and Parental Controls. **[Navigation Patterns]**

UX-DR4: Guide the authorised parent through age, grade, Finnish, optional English, daily duration and privacy controls. Highlight invalid fields and allow later editing. **[UJ01]**

UX-DR5: Display per-page processing and verification for phone or PDF input. Retake page 45 without losing pages 42–44 and 46–49. Support adding more pages later. **[UJ02]**

UX-DR6: Switch between printed pages and sections, select 42–49 and show eight verified pages. Block invalid publication. Preview Emma, fractions, target 3, Friday, 15 minutes and strict content scope separately from time mode. **[UJ03]**

UX-DR7: Start or resume directly from Today. Show subject, topic, printed page, objective and exercise count. Keep the Finnish question above English, ⅓ and ¼ choices and editable reasoning. Keep Näytä kirja, Vihje and Tarkista accessible. **[UJ04]**

UX-DR8: Allow translation and hints before the first attempt. Ask for missing reasoning. Use equal wholes, diagrams and smaller steps without giving away the solution. After assisted work invite a new independent attempt under FR30. **[UJ05]**

UX-DR9: Integrate recall into Today. Show a fresh problem after two or three days, return an unresolved concept to practice and identify the separate seven-day check. **[UJ06]**

UX-DR10: Show each authorised child together with the evidence behind one recommended activity. Allow a parent to practise together, edit the assignment or continue observing without diagnostic labels. **[UJ07]**

UX-DR11: Inherit the active workspace layout automatically. **[DS01]**

UX-DR12: Reuse existing colours and semantic design tokens. **[DS02]**

UX-DR13: Inherit existing typography and font families. **[DS03]**

UX-DR14: Preserve existing spacing, borders, shadows and corner radii. **[DS04]**

UX-DR15: Reuse existing icons and icon styling. **[DS05]**

UX-DR16: Reuse existing buttons, dialogs, cards and navigation patterns. **[DS06]**

UX-DR17: Preserve light and dark theme compatibility. **[DS07]**

UX-DR18: Follow existing responsive layout conventions. **[DS08]**

UX-DR19: Follow existing internationalisation patterns. **[DS09]**

UX-DR20: Avoid new UI frameworks or component dependencies. **[DS10]**

UX-DR21: Isolate school-specific components from shared components. **[DS11]**

UX-DR22: Evaluate existing components before creating new ones. **[DS12]**

UX-DR23: Preserve accessibility and keyboard navigation. **[DS13]**

UX-DR24: Support student-friendly touch interactions. **[DS14]**

UX-DR25: Verify visual compatibility after upstream updates. **[DS15]**

#### Component responsibilities

UX-DR26: `StudentProfileEditor` — Edit age, grade, language and preferences. Identify invalid fields before saving. **[CP01]**

UX-DR27: `ParentalControlsPanel` — Configure privacy, permissions, time mode and limits for the selected child. **[CP02]**

UX-DR28: `TextbookImporter` — Import photographs or a PDF, show processing status and retry failed items. **[CP03]**

UX-DR29: `PageVerificationGrid` — Review thumbnails and printed numbers, correct or replace individual pages. **[CP04]**

UX-DR30: `TextbookScopeSelector` — Select pages, ranges or sections and confirm the verified count. **[CP05]**

UX-DR31: `AssignmentEditor` — Set objectives, deadlines, daily duration and mastery targets. **[CP06]**

UX-DR32: `AssignmentPreview` — Check student, material and settings before publishing or returning to edit. **[CP07]**

UX-DR33: `FamilyOverview` — Compare progress across authorised children and open one child’s evidence. **[CP08]**

UX-DR34: `LearningRecommendationCard` — Pair an observed difficulty with one practical action and its evidence. **[CP09]**

UX-DR35: `TodayAssignmentCard` — Start a new assignment or resume the last saved exercise. **[CS01]**

UX-DR36: `LearningObjective` — State today’s goal in age-appropriate language. **[CS02]**

UX-DR37: `ExerciseWorkspace` — Present one exercise with its source, objective and progress. **[CS03]**

UX-DR38: `TextbookSourceViewer` — Inspect the original assigned page and return to the answer. **[CS04]**

UX-DR39: `TranslationPanel` — Toggle optional English alongside the Finnish original without changing notation. **[CS05]**

UX-DR40: `AnswerInput` — Type, handwrite or draw and edit the draft before checking. **[CS06]**

UX-DR41: `ProgressiveHelp` — Reveal a hint, visual explanation or smaller step as needed. **[CS07]**

UX-DR42: `AnswerFeedback` — Explain what worked and offer a specific next step or retry. **[CS08]**

UX-DR43: `SessionSummary` — Review accomplishments and the next learning activity. **[CS09]**

UX-DR44: `ReviewCard` — Start a due recall activity or show that reviews are caught up. **[CS10]**

UX-DR45: `MasteryIndicator` — Show evidenced mastery and target independently on a five-level scale. **[CC01]**

UX-DR46: `AssignmentProgress` — Label completed and remaining exercises. **[CC02]**

UX-DR47: `LearningTimeIndicator` — Show daily allowance and explain the configured stopping rule. **[CC03]**

UX-DR48: `AchievementBadge` — Recognise a specific accomplishment and explain how it was earned. **[CC04]**

UX-DR49: `MathVisualisation` — Present fractions and other mathematical models with accessible descriptions. **[CC05]**

UX-DR50: `SaveStatus` — Distinguish saving, saved and failed states and offer safe recovery. **[CC06]**

UX-DR51: `ScopeIndicator` — Identify the textbook and permitted printed pages. **[CC07]**

#### Learning interactions and feedback

UX-DR52: Touch — Primary tablet interaction. **[CX01]**

UX-DR53: Keyboard and mouse — Full desktop navigation and input. **[CX02]**

UX-DR54: Handwriting — Mathematical answers and reasoning. **[CX03]**

UX-DR55: Drawing — Visual explanations and problem solving. **[CX04]**

UX-DR56: Camera — Capture textbook pages through the browser. **[CX05]**

UX-DR57: Drag and drop — Where supported by approved exercises, with an accessible alternative. **[CX06]**

UX-DR58: Text — Numerical answers and written explanations. **[CX07]**

UX-DR59: Student — Start today's work with one primary action. **[CX08]**

UX-DR60: Student — Resume the last saved exercise. **[CX09]**

UX-DR61: Student — Reveal English alongside the Finnish instruction. **[CX10]**

UX-DR62: Student — Request a hint and reveal further support progressively. **[CX11]**

UX-DR63: Student — Switch between writing and drawing without losing work. **[CX12]**

UX-DR64: Student — Correct mistakes and retry with constructive guidance. **[CX13]**

UX-DR65: Student — See which skills have improved. **[CX14]**

UX-DR66: Student — Finish with automatic saving and a short celebration of progress. **[CX15]**

UX-DR67: Parent — Photograph pages or upload a PDF. **[CX16]**

UX-DR68: Parent — Verify recognised pages and correct or recapture problem material. **[CX17]**

UX-DR69: Parent — Create an assignment from two verified pages in under two minutes. **[CX18]**

UX-DR70: Parent — Review all authorised children together. **[CX19]**

UX-DR71: Parent — Identify recurring mistakes and knowledge gaps. **[CX20]**

UX-DR72: Parent — Find one practical action for a difficulty in under one minute. **[CX21]**

UX-DR73: Parent — Inspect and control stored student information. **[CX22]**

UX-DR74: First assignment — Emma starts without adult instructions. **[CX23]**

UX-DR75: Language difficulty — Translation resolves the obstacle. **[CX24]**

UX-DR76: Incorrect answer — Emma feels comfortable trying again. **[CX25]**

UX-DR77: Independent success — Emma can explain what she understood. **[CX26]**

UX-DR78: Delayed recall — Emma remembers and applies the idea on a later day. **[CX27]**

UX-DR79: Parent review — Alex identifies a difficulty and knows what to do. **[CX28]**

UX-DR80: Voluntary return — Emma chooses to practise again. **[CX29]**

UX-DR81: Start — Open today's assignment with one action. **[DE01]**

UX-DR82: Understand the goal — Read what the student should be able to do. **[DE02]**

UX-DR83: Explore — Read the assigned explanation and examples. **[DE03]**

UX-DR84: Try — Attempt an exercise independently. **[DE04]**

UX-DR85: Translate — Request English alongside the Finnish instruction. **[DE05]**

UX-DR86: Get help — Reveal progressive hints without immediately revealing the answer. **[DE06]**

UX-DR87: Visualise — Explore diagrams and visual explanations. **[DE07]**

UX-DR88: Correct — Identify and correct misunderstandings. **[DE08]**

UX-DR89: Explain — Show reasoning through words or drawings. **[DE09]**

UX-DR90: Apply — Solve a fresh problem independently. **[DE10]**

UX-DR91: Recognise progress — Receive encouragement and achievements grounded in evidence. **[DE11]**

UX-DR92: Finish — Review accomplishments and remaining objectives. **[DE12]**

UX-DR93: Remember — Revisit the concept after a delay. **[DE13]**

UX-DR94: Start an available assignment — One primary action. **[DE14]**

UX-DR95: Resume learning — Restore the last saved exercise. **[DE15]**

UX-DR96: Request translation — Preserve the original question and current answer. **[DE16]**

UX-DR97: Request assistance — Stay within the exercise. **[DE17]**

UX-DR98: Receive locally evaluated feedback — Within one second at the 95th percentile. **[DE18]**

UX-DR99: Receive the first validated AI explanation text — Within five seconds at the 95th percentile. **[DE19]**

UX-DR100: Learn independently — Complete at least two of three pilot sessions without parental teaching. **[DE20]**

UX-DR101: Demonstrate early retention — Independently solve and explain a fresh problem after two or three days. **[DE21]**

UX-DR102: Create a two-page assignment — Under two minutes from verified pages. **[DE22]**

UX-DR103: Review progress — Parent identifies a difficulty and one relevant action in under one minute. **[DE23]**

UX-DR104: Preserve existing workspace navigation. **[JP01]**

UX-DR105: Provide one primary action per student screen. **[JP02]**

UX-DR106: Automatically save learning progress. **[JP03]**

UX-DR107: Preserve answers when switching views. **[JP04]**

UX-DR108: Reveal assistance progressively. **[JP05]**

UX-DR109: Keep all learning content within approved scope. **[JP06]**

UX-DR110: Separate completion, mastery and XP. **[JP07]**

UX-DR111: Provide recoverable errors without duplicate rewards. **[JP08]**

UX-DR112: Enforce parent-configured time policies throughout. **[JP09]**

UX-DR113: Support keyboard, touch, handwriting and drawing. **[JP10]**

UX-DR114: Preserve Finnish originals when translating. **[JP11]**

UX-DR115: Provide evidence-based parental recommendations. **[JP12]**

UX-DR116: Avoid punitive error messages. **[AV01]**

UX-DR117: Describe the attempt without labelling the child. **[AV02]**

UX-DR118: Reveal options progressively. **[AV03]**

UX-DR119: Respect parent-configured time limits. **[AV04]**

UX-DR120: Focus on personal improvement. **[AV05]**

UX-DR121: Present mastery as gradual development. **[AV06]**

UX-DR122: Encourage independent attempts. **[AV07]**

UX-DR123: Keep animations and rewards restrained. **[AV08]**

UX-DR124: Offer accessible English translation. **[AV09]**

UX-DR125: Explain what progress is recorded and shared in age-appropriate language. **[AV10]**

UX-DR126: Welcome the student by showing an attainable objective and an inviting assigned example. Make reasoning, optional help and correction available in place. Recognise an actual change in reasoning, reduced help or delayed recall in the closing summary. **[EM01–10, AP01–10]**

UX-DR127: Let the parent verify the original page, actual evidence and the child’s next independent step from the overview. During the family pilot record whether they can decide when to help without opening every answer. **[EM11–16, CX28]**

UX-DR128: Correct answer — Recognise what the student understood. **[FP01]**

UX-DR129: Incorrect answer — Encourage another attempt. **[FP02]**

UX-DR130: Repeated difficulty — Offer progressive assistance. **[FP03]**

UX-DR131: Independent success — Recognise achievement and record evidence. **[FP04]**

UX-DR132: Mastery improvement — Explain what the student can now do. **[FP05]**

UX-DR133: Technical failure — Preserve work and offer retry. **[FP06]**

UX-DR134: Time approaching limit — Give a gentle reminder. **[FP07]**

UX-DR135: Session completed — Summarise accomplishments and next steps. **[FP08]**

UX-DR136: Parent observation — Present evidence and one practical recommendation. **[FP09]**

#### Visual system

UX-DR137: Inherit background, foreground, card, primary, muted foreground, border, success, warning and destructive variables from web/app/globals.css. Check both themes against the approved references and verify actual foreground contrast. **[Colour System]**

UX-DR138: Use the approved semantic treatment — Primary for Start and Continue. **[VC01]**

UX-DR139: Use the approved semantic treatment — Primary accent for selection. **[VC02]**

UX-DR140: Use the approved semantic treatment — Success for correct answers. **[VC03]**

UX-DR141: Use the approved semantic treatment — Gentle warning with explanation for mistakes. **[VC04]**

UX-DR142: Use the approved semantic treatment — Primary and success for progress. **[VC05]**

UX-DR143: Use the approved semantic treatment — Neutral for untested knowledge. **[VC06]**

UX-DR144: Use the approved semantic treatment — Accent and success for achievements. **[VC07]**

UX-DR145: Use the approved semantic treatment — Destructive for technical failures. **[VC08]**

UX-DR146: Apply the workspace type scale (student / parent) — Page title · 27–30px for both roles. **[VT01]**

UX-DR147: Apply the workspace type scale (student / parent) — Objective · 20–24px / 18–20px. **[VT02]**

UX-DR148: Apply the workspace type scale (student / parent) — Question · 20–24px / 16px. **[VT03]**

UX-DR149: Apply the workspace type scale (student / parent) — Explanation · 18px / 16px. **[VT04]**

UX-DR150: Apply the workspace type scale (student / parent) — Translation · 16–18px / 16px. **[VT05]**

UX-DR151: Apply the workspace type scale (student / parent) — Mathematics · 22–28px / 18–22px. **[VT06]**

UX-DR152: Apply the workspace type scale (student / parent) — Buttons · 16px / existing size. **[VT07]**

UX-DR153: Apply the workspace type scale (student / parent) — Supporting text · 14–16px / existing size. **[VT08]**

UX-DR154: Keep reading line height at 1.5–1.7 and verify Finnish ä, ö, å and rendered fractions at 200% enlargement. **[Typography System]**

UX-DR155: Verify layout against the approved spacing rules — Existing Tailwind spacing scale. **[VS01]**

UX-DR156: Verify layout against the approved spacing rules — 12px dashboard gaps. **[VS02]**

UX-DR157: Verify layout against the approved spacing rules — 16–24px student card padding. **[VS03]**

UX-DR158: Verify layout against the approved spacing rules — 20–24px exercise spacing. **[VS04]**

UX-DR159: Verify layout against the approved spacing rules — Student touch targets at least 44 × 44px. **[VS05]**

UX-DR160: Verify layout against the approved spacing rules — Existing corner radii. **[VS06]**

UX-DR161: Verify layout against the approved spacing rules — Existing content containers. **[VS07]**

UX-DR162: Verify layout against the approved spacing rules — Active sidebar. **[VS08]**

UX-DR163: Verify layout against the approved spacing rules — Active page header. **[VS09]**

UX-DR164: Verify layout against the approved spacing rules — Existing container queries. **[VS10]**

#### Controls, navigation and state

UX-DR165: Inherit workspace design tokens. **[CB01]**

UX-DR166: Support light and dark themes. **[CB02]**

UX-DR167: Provide default, hover, focus, active and disabled states where applicable. **[CB03]**

UX-DR168: Include loading, empty, error and recovery states. **[CB04]**

UX-DR169: Keep student targets at least 44 × 44px. **[CB05]**

UX-DR170: Support keyboard and assistive technologies. **[CB06]**

UX-DR171: Preserve work during interruptions. **[CB07]**

UX-DR172: Support Finnish and optional English translation. **[CB08]**

UX-DR173: Enforce role permissions and textbook boundaries. **[CB09]**

UX-DR174: Respect reduced-motion preferences. **[CB10]**

UX-DR175: Adapt to available workspace width. **[CB11]**

UX-DR176: Isolate educational components from unrelated upstream functionality. **[CB12]**

UX-DR177: Use the primary button treatment. Student example — Check answer. Parent example — Publish assignment. **[BH01]**

UX-DR178: Use the secondary button treatment. Student example — Show hint. Parent example — Preview assignment. **[BH02]**

UX-DR179: Use the ghost button treatment. Student example — English translation. Parent example — Edit preferences. **[BH03]**

UX-DR180: Use the danger button treatment. Student example — no destructive action. Parent example — Delete assignment. **[BH04]**

UX-DR181: Use the loading button treatment. Student example — Checking answer…. Parent example — Importing pages…. **[BH05]**

UX-DR182: Give students one primary action per screen. Use the existing large button size with a 48px minimum height. **[Button Hierarchy]**

UX-DR183: Prepopulate settings from the student profile. **[FM01]**

UX-DR184: Group related settings into logical sections. **[FM02]**

UX-DR185: Reveal advanced options progressively. **[FM03]**

UX-DR186: Validate individual fields inline. **[FM04]**

UX-DR187: Preserve entered information after errors. **[FM05]**

UX-DR188: Explain invalid textbook selections by page number. **[FM06]**

UX-DR189: Preview assignments before publishing. **[FM07]**

UX-DR190: Confirm destructive changes. **[FM08]**

UX-DR191: Clearly identify required and optional fields. **[FM09]**

UX-DR192: Preserve the existing workspace sidebar. **[S12-NP01]**

UX-DR193: Display only authorised destinations. **[S12-NP02]**

UX-DR194: Default students to Today. **[S12-NP03]**

UX-DR195: Default parents to Overview. **[S12-NP04]**

UX-DR196: Resume the last saved exercise. **[S12-NP05]**

UX-DR197: Return from textbook inspection without losing answers. **[S12-NP06]**

UX-DR198: Preserve browser back-navigation behaviour within the authorised session. **[S12-NP07]**

UX-DR199: Collapse navigation on narrow screens. **[S12-NP08]**

UX-DR200: English translation — Inline expandable content. **[MO01]**

UX-DR201: Hint — Inline progressive disclosure. **[MO02]**

UX-DR202: Visual explanation — Within the exercise. **[MO03]**

UX-DR203: Textbook source — Side panel or returnable full-width view. **[MO04]**

UX-DR204: Assignment preview — Dedicated preview view. **[MO05]**

UX-DR205: Destructive action — Existing ConfirmDialog. **[MO06]**

UX-DR206: Time limit reached — Clear stopping or continuation prompt matching the time policy. **[MO07]**

UX-DR207: Achievement — Brief, non-blocking acknowledgement. **[MO08]**

UX-DR208: No assignments — Explain that no work is assigned. **[ES01]**

UX-DR209: All work complete — Recognise completion. **[ES02]**

UX-DR210: No textbook imported — Guide the parent to import one. **[ES03]**

UX-DR211: Textbook processing — Show page-level progress. **[ES04]**

UX-DR212: Unreadable page — Request replacement of that page. **[ES05]**

UX-DR213: Exercise loading — Preserve the workspace and show progress. **[ES06]**

UX-DR214: Connection interrupted — Retain the draft and reconnect safely. **[ES07]**

UX-DR215: Provider unavailable — Offer retry without duplicate attempts. **[ES08]**

UX-DR216: Insufficient mastery evidence — Display “Not assessed yet.”. **[ES09]**

UX-DR217: Reuse existing dashboard search conventions. **[SF01]**

UX-DR218: Filter parent assignments by child, subject and status. **[SF02]**

UX-DR219: Find textbook content by page and section. **[SF03]**

UX-DR220: Provide simple student assignment filters. **[SF04]**

UX-DR221: Preserve filters when returning from details. **[SF05]**

UX-DR222: Prevent search from exposing unauthorised material. **[SF06]**

#### Responsive behaviour and accessibility

UX-DR223: Below 520px of usable content after sidebar and gutters — Stack content in one column. **[RD01]**

UX-DR224: 520–799px of usable content after sidebar and gutters — Use two columns where appropriate. **[RD02]**

UX-DR225: 800px and above of usable content after sidebar and gutters — Use existing multi-column grids. **[RD03]**

UX-DR226: All widths — Show one active exercise. **[RD04]**

UX-DR227: All widths — Preserve answers during resizing. **[RD05]**

UX-DR228: All widths — Support portrait and landscape. **[RD06]**

UX-DR229: Narrow screens — Open a full-width textbook view with a return action. **[RD07]**

UX-DR230: Wider screens — Allow side-by-side textbook and exercise views. **[RD08]**

UX-DR231: Touch devices — Support finger and stylus input. **[RD09]**

UX-DR232: All widths — Preserve workspace navigation conventions. **[RD10]**

UX-DR233: Verify normal text contrast of at least 4.5:1. **[AC01]**

UX-DR234: Verify large text contrast of at least 3:1. **[AC02]**

UX-DR235: Verify student touch targets at least 44 × 44px. **[AC03]**

UX-DR236: Verify complete keyboard navigation. **[AC04]**

UX-DR237: Verify visible, unobscured focus indicators. **[AC05]**

UX-DR238: Verify screen-reader-compatible controls and status messages. **[AC06]**

UX-DR239: Verify support 200% text enlargement. **[AC07]**

UX-DR240: Verify pair colour with another cue for meaning. **[AC08]**

UX-DR241: Verify respect reduced-motion preferences. **[AC09]**

UX-DR242: Verify accessible mathematical expressions. **[AC10]**

UX-DR243: Verify text alternatives for educational diagrams. **[AC11]**

UX-DR244: Verify alternatives to handwriting and drawing where educationally equivalent. **[AC12]**

UX-DR245: Verify correct Finnish and English language markup. **[AC13]**

UX-DR246: Verify accessible validation and recovery messages. **[AC14]**

UX-DR247: Verify support light, dark and high-contrast environments. **[AC15]**

UX-DR248: Verify preserve focus when opening and closing supporting content. **[AC16]**

UX-DR249: Record applicable WCAG 2.2 AA checks, including visible focus, contrast and non-colour cues in both themes. Combine automated checks, keyboard-only use, VoiceOver, NVDA and family testing on physical devices including users with disabilities. **[VA01–10, Testing Strategy]**

UX-DR250: Run WA01–06 at their PRD priorities. P0 includes Chrome on Windows and macOS, Safari on iPad and macOS, and phone camera capture. P1 covers Windows Edge and Android tablet Chrome. P2 covers desktop Firefox. **[Platform Strategy, Testing Strategy]**

UX-DR251: Tablet learning — Complete a lesson using touch alone. **[AT01]**

UX-DR252: Handwriting — Write, edit and submit an answer. **[AT02]**

UX-DR253: Drawing — Draw and review a fraction model. **[AT03]**

UX-DR254: Screen rotation — Preserve answers and exercise state. **[AT04]**

UX-DR255: Text enlargement — Complete applicable journeys at 200%. **[AT05]**

UX-DR256: Keyboard navigation — Complete applicable journeys without a mouse. **[AT06]**

UX-DR257: Screen reader — Understand questions, controls and feedback. **[AT07]**

UX-DR258: Smartphone capture — Capture, order and submit two textbook pages. **[AT08]**

UX-DR259: Theme switching — Maintain required contrast in both themes. **[AT09]**

UX-DR260: Network interruption — Recover confirmed progress without duplicate rewards. **[AT10]**

UX-DR261: Parent dashboard — Identify a difficulty and recommended action within one minute. **[AT11]**

UX-DR262: Shared device — Switching accounts exposes no previous user’s protected information. **[AT12]**

### FR Coverage Map

- FR01: Epic 1 — Parents can create and manage multiple student profiles.
- FR02: Epic 1 — Parents can configure age, grade, learning objectives and language preferences.
- FR03: Epic 1 — Parents can inspect, correct and delete student information.
- FR04: Epic 1 — Parents can control which student information is collected and retained.
- FR05: Epic 1 — Parents can control automatic profile updates.
- FR06: Epic 1 — Students can access only their authorised learning environment.
- FR07: Epic 2 — Parents can import PDF textbooks.
- FR08: Epic 2 — Parents can photograph individual textbook pages.
- FR09: Epic 2 — Parents can capture multiple pages and add pages incrementally.
- FR10: Epic 2 — DeepTutor can identify printed page numbers, chapters, sections, exercises and diagrams.
- FR11: Epic 2 — DeepTutor can identify uncertain, missing, duplicate or unreadable pages.
- FR12: Epic 2 — Parents can verify and correct recognised textbook content.
- FR13: Epic 2 — Families can maintain a persistent bookshelf organised by student, grade and subject.
- FR14: Epic 3 — Parents can select textbooks, chapters, sections or page ranges for an assignment.
- FR15: Epic 3 — Parents can specify learning objectives and deadlines.
- FR16: Epic 3 — Parents can select one of five mastery targets.
- FR17: Epic 3 — Parents can configure daily learning duration.
- FR18: Epic 3 — Parents can select strict, flexible or limited-extension time modes.
- FR19: Epic 3 — DeepTutor can enforce strict textbook boundaries throughout learning.
- FR20: Epic 3 — Students can inspect the original textbook source supporting a learning activity.
- FR21: Epic 4 — Students can access their assigned learning activities and resume unfinished work.
- FR22: Epic 4 — Students can study Finnish textbook content with optional English translation.
- FR23: Epic 4 — Students can submit answers using text, handwriting and drawings.
- FR24: Epic 5 — Students can request progressively more detailed assistance.
- FR25: Epic 5 — Students can explore explanations through diagrams, everyday examples, textbook passages and smaller steps.
- FR26: Epic 4 — DeepTutor can generate age-appropriate explanations and exercises.
- FR27: Epic 4 — DeepTutor can distinguish language assistance from mathematical assistance.
- FR28: Epic 4 — DeepTutor can validate generated mathematical solutions and withhold unsuitable content.
- FR29: Epic 5 — DeepTutor can identify a possible misconception from an answer and its reasoning.
- FR30: Epic 5 — DeepTutor can adjust exercise difficulty within the assigned objective.
- FR31: Epic 5 — DeepTutor can change the teaching method when a student continues to struggle.
- FR32: Epic 5 — Students can correct mistakes and explain their revised understanding.
- FR33: Epic 5 — DeepTutor can provide a fresh independent exercise after assisted learning.
- FR34: Epic 6 — DeepTutor can assess each learning objective against five mastery levels.
- FR35: Epic 6 — DeepTutor can collect and evaluate all eight approved mastery evidence dimensions.
- FR36: Epic 6 — DeepTutor can distinguish assisted performance from independent performance.
- FR37: Epic 6 — DeepTutor can schedule and conduct delayed knowledge checks.
- FR38: Epic 6 — DeepTutor can identify untested concepts and return insufficiently mastered concepts to practice.
- FR39: Epic 8 — Students can earn XP for demonstrated learning progress.
- FR40: Epic 8 — Students can earn achievement badges for specific accomplishments.
- FR41: Epic 8 — Students can receive progress celebrations based on demonstrated improvement.
- FR42: Epic 8 — DeepTutor can maintain academic mastery independently of rewards.
- FR43: Epic 7 — Parents can review all their children's assignment progress, mastery and learning activity.
- FR44: Epic 7 — Parents can distinguish recurring knowledge gaps from isolated mistakes.
- FR45: Epic 7 — Parents can receive practical learning recommendations based on observed evidence.
- FR46: Epic 4 — Students can continue learning across devices, interruptions and external provider failures.

## Epic List

All eight epics are required for the Grade 4 mathematics MVP. P1 indicates delivery order only. Apply security, scope, bilingual UX, accessibility, performance, migration, recovery and upstream regression checks throughout.

### Epic 1: Secure Family Learning Environment

Alex creates separate learner profiles, manages privacy and authorises processing. Emma signs in to her own workspace. Establish module isolation, baseline tests and reversible storage changes with the first usable controls. Verify sibling isolation and revocation.

**FRs covered** — FR01, FR02, FR03, FR04, FR05, FR06

**Prerequisites** — Existing DeepTutor only · **Priority** — P0

### Epic 2: Digital Textbook Library

Alex imports photographs or PDFs into a persistent bookshelf. Detect printed references, Finnish text, diagrams and mathematical notation. Replace unreadable page 45 without losing surrounding pages, verify the result and add more pages later.

**FRs covered** — FR07, FR08, FR09, FR10, FR11, FR12, FR13

**Prerequisites** — 1 · **Priority** — P0

### Epic 3: Parent-Controlled Learning Assignments

Alex selects verified pages or sections, sets a goal, mastery target, deadline and daily time policy, previews and publishes. Create a two-page assignment in under two minutes. Emma can inspect its source while excluded pages stay inaccessible.

**FRs covered** — FR14, FR15, FR16, FR17, FR18, FR19, FR20

**Prerequisites** — 1–2 · **Priority** — P0

### Epic 4: Independent Interactive Learning

Emma starts from Today, reads a Finnish exercise, optionally reveals English and responds by typing, handwriting or drawing. Validate content before delivery, preserve language-only independence and resume confirmed progress across devices and provider failures without duplicate attempts.

**FRs covered** — FR21, FR22, FR23, FR26, FR27, FR28, FR46

**Prerequisites** — 1–3 · **Priority** — P0

### Epic 5: Adaptive Teaching and Mistake Recovery

Emma can correct a comparison such as ¼ versus ⅓ with progressive hints, diagrams, everyday examples and smaller steps. Adapt difficulty under FR30 and offer a fresh independent problem after help.

**FRs covered** — FR24, FR25, FR29, FR30, FR31, FR32, FR33

**Prerequisites** — 4 · **Priority** — P0

### Epic 6: Knowledge Mastery and Retention

Emma sees demonstrated and untested objectives. Evaluate all eight evidence dimensions and five levels, distinguish assisted work, schedule targeted revision and keep early recall separate from the seven-day test.

**FRs covered** — FR34, FR35, FR36, FR37, FR38

**Prerequisites** — 4–5 · **Priority** — P0

### Epic 7: Parental Insights and Intervention

Alex reviews all authorised children, progress, assistance and mastery. Apply FR44 to distinguish recurring errors from isolated ones. Alex identifies a specific difficulty and a practical response in under one minute.

**FRs covered** — FR43, FR44, FR45

**Prerequisites** — 1–6 · **Priority** — P0

### Epic 8: Motivation and Meaningful Achievements

Emma receives XP, badges and brief celebrations for genuine improvement, including independent solutions, corrections and retained knowledge. Keep academic mastery independent of rewards and avoid penalties or pressure.

**FRs covered** — FR39, FR40, FR41, FR42

**Prerequisites** — 4–6, independent of Epic 7 · **Priority** — P1

### Delivery milestones

- M1 · Epic 1 — Secure family setup
- M2 · Epics 2–3 — Verified material assigned
- M3 · Epic 4 — Independent lesson completed
- M4 · Epics 5–6 — Adaptive support and evidenced mastery
- M5 · Epics 7–8 — Family insights and meaningful recognition

## Epic 1: Secure Family Learning Environment

Alex can create separate learning spaces, exercise parental controls and recover family records safely. Emma can enter only her own authorised workspace. This epic covers UJ01 and FR01–06.

**Scope for all stories.** Use synthetic accounts, isolated storage and stubbed providers. Introduce only the records needed by the current story. Require separate approval before migrations or dependency changes. For each storage change, test upgrade, restart and rollback on a disposable copy. Preserve the existing application outside School Learning. Check changed UI in Classic and Modern with keyboard, touch and accessible errors. Guard every school operation on the server. Keep tests for these controls as later epics add real assignments, attempts and provider jobs.

**Implementation assumptions.** For the self-hosted pilot, use existing local identities and guardian records. A parent creating a new child receives an initial link limited to that child. The administrator controls linking an existing child. The first parent landing page can list authorised profiles before Epic 7 adds reports. Where later activities are unavailable, test the current policy with synthetic records or a preview of the effective settings.

### Story 1.1: Access School Learning within the existing workspace

As a student with a DeepTutor learner account,
I want to open School Learning from the workspace,
So that I can start in a familiar environment.

**Acceptance Criteria:**

**Given** a recorded synthetic baseline and an enabled school module
**When** a learner opens School Learning from the sidebar
**Then** /school opens Today with an age-appropriate empty state
**And** it shows no AI prompt, model selector or provider configuration.

**Given** either workspace layout
**When** the learner switches themes and uses the landing page at 390, 820 and 1440px
**Then** the inherited navigation, page bar behaviour and typography remain consistent
**And** keyboard focus, 200% text enlargement and student targets of at least 44 × 44px remain usable.

**Given** a signed-out visitor or a host with authentication disabled
**When** a protected school page or resource is requested
**Then** the visitor receives no protected content
**And** unrelated DeepTutor authentication behaviour remains unchanged.

**Given** the proposed school manifest and a synthetic retained-data fixture
**When** source and wheel ownership checks run and the module is disabled
**Then** no duplicate paths exist and school navigation and protected operations become unavailable
**And** retained data is unchanged and the baseline CLI, SDK, WebSocket and workspace checks show zero new failures.

_References — FR06 · NFR08–09, NFR25–26, NFR29–30 · AR01–03, AR12, AR14 · UX-DR1–3, 11–25, 192–194, 199, 223–236 (landing page)_

### Story 1.2: Grant and revoke school parent authority

As the household administrator,
I want to grant or revoke school parent authority for an eligible account,
So that I control who can use parent functions.

**Acceptance Criteria:**

**Given** a standard adult account without school authority
**When** the administrator grants parent authority and the adult opens /school
**Then** the adult sees the parent Overview with an empty child list
**And** the grant alone exposes no existing child or report.

**Given** an ordinary user, a learner and an administrator
**When** an ordinary user tries to grant authority or the administrator selects a learner as parent
**Then** the server rejects the change and leaves existing privileges intact
**And** administration alone never grants access to school learning records.

**Given** a parent with an open session
**When** the administrator revokes the role
**Then** the next protected operation is denied without requiring a new login
**And** the audit record identifies the actor, target, action and time without credentials or profile content.

_References — FR01, FR06 · NFR08–09, NFR11 · AR02–03 · AS01–07, AS16, AS19 · UX-DR3, 193, 195_

### Story 1.3: Create and distinguish two learner profiles

As an authorised parent,
I want to add each child to My Children,
So that their settings and learning records remain separate.

**Acceptance Criteria:**

**Given** Alex has parent authority and no linked children
**When** he creates Emma and a second learner using the existing account workflow
**Then** each learner has a distinct stable identity and a separate active creator link
**And** both appear after reload, without requesting identity documents or granting access to any pre-existing child.

**Given** two linked children and synthetic history entries scoped to each
**When** Alex selects each profile in turn
**Then** each view returns only that learner’s settings and history
**And** neither a sibling nor an unrelated parent can retrieve the other child's profile by ID.

**Given** a duplicate creation request or an interruption between account creation and linking
**When** creation is retried
**Then** a successful retry leaves one usable profile and one link for that request
**And** an unresolved partial record remains inaccessible and cannot claim an existing account.

_References — FR01, FR06 · NFR08–09, NFR22 · AR03, AR06 · architecture AV04 · UX-DR26, 70, 184, 186–187, 191_

### Story 1.4: Control access to an existing learner

As the household administrator,
I want to grant individual permissions for an existing child and revoke them independently,
So that each parent sees only the children and controls entrusted to them.

**Acceptance Criteria:**

**Given** two eligible parents and two learners
**When** the administrator links Alex to Emma with profile management only
**Then** the school policy allows the authorised profile operation only for Emma
**And** denies ungranted operations, including retention, provider consent and deletion, even when workspace membership is shared.

**Given** an active relationship
**When** a parent attempts to self-link or widen their own grant
**Then** the request fails and the permissions remain unchanged
**And** the policy tests exercise each existing guardian grant and GP01–GP05 with both permitted and denied cases.

**Given** two authorised links to Emma
**When** one is revoked while its parent has the profile open
**Then** subsequent reads, writes and protected event delivery through that link are denied, including reconnect and replay
**And** the other authorised link continues to work and the revocation is audited.

_References — FR01, FR06 · NFR08–09, NFR14 · AR03 · GP01–05, architecture AV02 · UX-DR3, 27, 193, 246_

### Story 1.5: Set Grade 4 learning preferences

As Emma’s authorised parent,
I want to set her learning preferences,
So that her next session uses Finnish Grade 4 mathematics with optional English support.

**Acceptance Criteria:**

**Given** Alex can manage Emma’s educational profile
**When** he saves age 10, Grade 4, a fractions objective, Finnish as primary language, English translation enabled and a 15-minute daily preference
**Then** the effective profile for a new session returns those values after reload
**And** the sibling’s preferences and the workspace interface language remain unchanged.

**Given** an invalid age or missing required field
**When** Alex submits the form
**Then** the invalid fields are identified inline and announced to assistive technology
**And** valid entries remain available for correction while the previously saved settings stay active.

**Given** the general learner profile can be edited through the existing account interface
**When** a learner changes it or submits a direct school settings request
**Then** parent-controlled school values remain unchanged
**And** the server rejects unauthorised school writes without changing unrelated account behaviour.

_References — FR02, FR06 · NFR08–09, NFR25 · AR03–04, AR12 · UX-DR4, 26, 183–187, 191, 245–246_

### Story 1.6: Choose what information is collected and retained

As a linked parent with retention permission,
I want to configure collection categories and retention for each child,
So that the school workspace keeps only permitted information.

**Acceptance Criteria:**

**Given** Emma’s parental controls show required and optional information separately
**When** Alex disables an optional category and saves a retention period
**Then** the settings persist after reload and apply only to Emma
**And** Emma can read a short age-appropriate explanation of what is recorded and shared.

**Given** the category is disabled
**When** a synthetic learning event includes a value in that category
**Then** no new value from it reaches storage, personalisation or an outgoing provider payload
**And** permitted categories continue to work.

**Given** a controlled clock and records on either side of the expiry boundary
**When** retention cleanup runs twice
**Then** expired values disappear from active records and derived inputs
**And** unexpired values and the sibling’s records remain unchanged.

_References — FR04, FR06 · NFR08, NFR10, NFR13 · DR02, DR07 · AR04 · UX-DR27, 73, 125, 184–185, 191_

### Story 1.7: Review changes suggested by learning activity

As Emma’s parent,
I want to approve lasting preferences while allowing permitted progress updates,
So that one request for help does not permanently change how Emma learns.

**Acceptance Criteria:**

**Given** automatic progress recording is permitted
**When** the same synthetic progress event arrives twice
**Then** the authorised update is recorded once
**And** disabled categories remain untouched.

**Given** Emma asks for a diagram once
**When** the preference policy evaluates that request
**Then** the current session may use a diagram immediately and Alex can review the proposed lasting change
**And** both rejection and no response leave the next session’s saved preference unchanged.

**Given** a pending preference proposal
**When** an authorised parent approves it
**Then** the next session uses the approved preference
**And** attempts to infer a diagnosis or automatically change age, permissions or provider controls produce no saved change.

_References — FR02, FR05 · NFR13, NFR22 · DR02, DR23 · AR04 · UX-DR26–27, 73, 125, 193_

### Story 1.8: Authorise external processing by purpose

As a linked parent with processing permission,
I want to see what leaves the household server and enable specific purposes,
So that I can control external use of Emma’s information.

**Acceptance Criteria:**

**Given** a configured provider and no prior permission
**When** Alex opens the processing controls
**Then** he sees the provider, purpose, data categories, retention period or unknown status and deletion options
**And** recognition, embeddings, exercise generation, evaluation, tutoring and translation default to disabled for student content.

**Given** only translation is enabled for Emma
**When** synthetic requests for all six purposes pass through the dispatch policy
**Then** only the translation stub receives the minimum permitted excerpt
**And** no sibling records, unrelated pages, personal identifiers or provider credentials appear in browser responses or diagnostic logs.

**Given** an enabled task with queued work and a pending retry
**When** permission is revoked before dispatch
**Then** neither request leaves the server and an unconfigured provider also receives zero requests
**And** non-local transfers of student information require encrypted transport.

_References — FR04, FR06 · NFR09–12 · DR05–06 · AR05 · AS12–16 · UX-DR27, 73, 184–185, 191_

### Story 1.9: Inspect, correct and delete school information

As a linked parent with student data permission,
I want to review, correct and delete Emma’s school information,
So that inaccurate or removed information no longer shapes her learning.

**Acceptance Criteria:**

**Given** an authorised parent viewing Emma’s stored school data
**When** Alex corrects a permitted value and reloads
**Then** the view and effective personalisation inputs use the corrected value
**And** the sibling’s information is unchanged.

**Given** an identified deletion scope
**When** Alex cancels the confirmation dialog
**Then** no record is changed
**And** focus returns to the initiating control.

**Given** synthetic school records, a derived input and a protected attachment linked to Emma
**When** Alex confirms deletion and retries after an interrupted cleanup
**Then** selected data becomes inaccessible immediately and cleanup removes it from active stores, attachments and personalisation without affecting unrelated records
**And** a minimal deletion marker supports recovery without storing deleted content. The UI distinguishes confirmed local removal from any unconfirmed provider deletion.

_References — FR03–04, FR06 · NFR08–09, NFR13 · AR04–06 · architecture AV04, AV12 · UX-DR26, 73, 180, 190, 205, 248_

### Story 1.10: Switch accounts safely on a shared device

As a family member using a shared tablet,
I want each account to open only its own authorised environment,
So that another person cannot see the previous user’s information.

**Acceptance Criteria:**

**Given** a parent has opened a protected child profile
**When** the device switches to a learner and the learner uses Back, refresh or a copied parent URL
**Then** the parent’s data and controls remain inaccessible, including during loading
**And** the learner reaches their own permitted view.

**Given** two siblings and an in-flight response for the first
**When** the second signs in before that response arrives
**Then** late responses and previous subscriptions cannot populate the second account’s view
**And** protected state is cleared on account or workspace change without sensitive records remaining in persistent browser storage.

**Given** an expired session or a signed-out visitor
**When** a private route is reopened
**Then** authenticated access is required and protected data is withheld
**And** anonymous crawlers receive an access denial or indexing exclusion for each private route.

_References — FR06 · NFR08–09, NFR14 · WA33–35 · AR03, AR12 · UX-DR193–195, 198, 262_

### Story 1.11: Recover family records without restoring revoked access

As a household administrator,
I want to verify a family backup before reopening School Learning,
So that recovery preserves valid profiles and respects later privacy decisions.

**Acceptance Criteria:**

**Given** a disposable installation with two learners, linked guardians and synthetic existing workspace data
**When** writers are stopped and a coordinated encrypted backup is restored offline
**Then** identity links, school records, assets, runtime data and each external workspace including hidden state match the backup inventory
**And** provider dispatch stays disabled during verification.

**Given** a backup predating a child-data deletion and a guardian revocation
**When** the restore check applies independently retained deletion and revocation markers and current expiry rules
**Then** removed information and revoked access remain unavailable after restart
**And** if marker currency cannot be established, affected records remain quarantined and no related job is dispatched.

**Given** an isolated pre-upgrade copy
**When** the school schema changes introduced so far are applied, restarted twice and rolled back using the verified backup
**Then** identifiers, ownership, relationships and checksums match the applicable expected state, accounting for documented changes and current privacy restrictions
**And** verification reports zero missing, duplicated, reassigned or unreadable retained records. A failed verification keeps affected data offline.

_References — FR03–04, FR06 · NFR08, NFR13, NFR21, NFR29–30 · AR06, AR13–14 · BK01–10, architecture AV12 · UX-DR73, 262 (privacy after recovery)_

## Epic 2: Digital Textbook Library

Alex can photograph a physical book or import a PDF, check the recognised material against the original and maintain a verified Grade 4 mathematics bookshelf for Emma. UJ02 covers FR07–13. Epic 1 supplies authenticated identities, relationships, privacy controls and recovery safeguards.

**Delivery boundary.** Finish with an authorised parent opening verified source pages and a tested service that returns only currently verified material for future assignment selection. Use synthetic consumers to test this contract before Epic 3. No assignment editor, tutoring or unrestricted student access to a book is required here.

**Shared acceptance conditions.** Apply AR02–06, AR09, AR12–14 and NFR08–14, NFR25–26, NFR29–30 to each affected surface. Check current parent authority, learner link and material permissions on every read, write, status query, thumbnail and asset request. Test sibling, unrelated parent and anonymous denials. Keep source files private and exclude sensitive content from logs. Respect retention and deletion across originals, derivatives, failed uploads and jobs. Add only storage needed by the current story and test its migration and restoration on isolated copies. Use approved synthetic fixtures and provider stubs in automated tests. Record actual phone and reviewed page results separately. Preserve keyboard, touch and accessible errors in both layouts.

### Story 2.1: Create a textbook on a child’s shelf

As a linked parent,
I want to organise a book by child, grade and subject,
So that I can return to the right material as the school year progresses.

**Acceptance Criteria:**

**Given** Alex has material management permission for Emma and her shelf is empty
**When** he opens Textbooks and creates Matematiikka 4 for Grade 4 mathematics
**Then** the empty view guides him to create the book and its card shows the title, grade, subject and zero verified pages
**And** the same book ID and metadata remain after signing out and back in.

**Given** Alex manages two children with identically titled books
**When** he switches the selected child and filters by grade and subject
**Then** only the matching child’s books appear
**And** a parent without access cannot discover either book by listing, filter counts or a direct ID.

**Given** a required subject is missing
**When** Alex saves the form
**Then** the invalid field receives an accessible error and no record is created
**And** the entered title and selected learner remain available for correction.

_References — FR13 · DR04 · UX-DR16, 183–187, 191, 210, 217, 222 · DM01_

### Story 2.2: Photograph and preview one physical textbook page

As a parent using a phone browser,
I want to preview and retake one photograph before accepting it,
So that a poor capture never becomes my source page.

**Acceptance Criteria:**

**Given** a supported phone on the secure household site and an authorised empty book
**When** Alex photographs page 42, previews it, retakes it and confirms the replacement
**Then** only the accepted image is submitted and the original can be reopened in the parent review view
**And** it remains unverified and unavailable to learning until explicitly verified.

**Given** camera access is denied or capture is cancelled
**When** Alex returns to the importer
**Then** the book remains selected, no page is added and the interface offers retry or an existing image file
**And** the interface never claims the cancelled capture was saved.

**Given** a corrupt, unsupported or oversized file
**When** the server validates its content, format and configured size limit
**Then** the upload fails with a safe explanation and no usable asset is created
**And** no provider receives the rejected file or any unaccepted preview.

_References — FR08 · WA05, WA10 · AS21–22 · UX-DR28, 56, 67, 187, 246, 250. Evaluate the existing camera input in web/components/chat/home/ChatComposer.tsx without importing the chat UI._

### Story 2.3: Capture and order several pages from a phone

As a parent,
I want to review the sequence of photographs before submitting a batch,
So that the book retains the intended reading order.

**Acceptance Criteria:**

**Given** two photos captured in reverse order
**When** Alex reorders the thumbnails with labelled controls and submits from the phone
**Then** the server preserves the confirmed order and the parent can reopen both images
**And** the order can be changed without dragging or using a mouse.

**Given** a batch with a blurry middle image
**When** Alex replaces that image before submission and rotates the phone
**Then** the other images retain their positions and the current preview remains usable
**And** the rejected image is excluded from the submission.

**Given** a partial upload failure or a lost acknowledgement
**When** Alex retries the failed upload using the original batch and item identifiers
**Then** each accepted item appears once
**And** previously confirmed items keep their IDs and do not require recapture.

_References — FR08–09 · WA05, WA10–11 · UX-DR5, 28, 52–53, 56, 67, 214, 258_

### Story 2.4: Import a PDF with faithful page previews

As a linked parent,
I want to import a PDF while keeping original pages intact,
So that I can check Finnish instructions, formulas and diagrams in context.

**Acceptance Criteria:**

**Given** a PDF with front matter and two reviewed mathematics pages
**When** Alex imports it into the selected book
**Then** each source page has a distinct stable locator and opens the corresponding original page
**And** previews preserve Finnish characters, fraction symbols and diagram relationships without treating the PDF position as a confirmed printed number.

**Given** an image-only PDF page
**When** no text layer can be extracted
**Then** the original image remains visible and the page is marked as needing recognition or review
**And** an empty extraction cannot count as a verified page.

**Given** a malformed or inaccessible PDF
**When** the importer cannot read it safely
**Then** Alex sees an actionable failure and can retry with a replacement file
**And** previously accepted pages remain unchanged and no partial result becomes eligible for learning.

_References — FR07, FR10 · NFR17 · DR14–15 · UX-DR28, 67, 181, 187. Evaluate physical page locators in deeptutor/reading/extract.py and rendering in web/components/reading/PdfPage.tsx through the optional reading integration._

### Story 2.5: Follow an import through interruption and retry

As a parent,
I want to see which pages are processing and recover interrupted work,
So that I can finish an import without starting over.

**Acceptance Criteria:**

**Given** the server has accepted a photo or PDF processing job
**When** Alex views its progress
**Then** the first visible status meets the WA20 p95 limit of two seconds under the PRD benchmark procedure
**And** page states update through completion, review or failure without a manual refresh. Processing completion never implies parent verification.

**Given** the browser disconnects or a worker stops during processing
**When** Alex reconnects and an expired job lease is reclaimed
**Then** the latest confirmed page states return and stale workers cannot overwrite them
**And** retrying failed items leaves successful items intact with no duplicate pages.

**Given** a transient service failure, cancellation or permission change
**When** the job coordinator evaluates another attempt
**Then** transient failures stop after three total attempts, and cancellation or lost authority blocks further dispatch
**And** uncertain external effects require reconciliation before a retry. The parent sees a safe recovery action when still authorised.

_References — FR07–09 · NFR06, NFR21–23, NFR28 · WA20, WA26, WA28 · UX-DR28, 181, 211, 214–215 · architecture AV13_

### Story 2.6: Recognise Finnish textbook structure and printed references

As a parent,
I want recognised page numbers, headings, exercises and diagrams alongside the source,
So that I can check the material against the physical book.

**Acceptance Criteria:**

**Given** equivalent photographs and PDF input with printed page 42 at PDF position 5
**When** recognition runs
**Then** the review shows printed page 42 separately from physical position 5 and retains the original locator
**And** the extracted chapter, section, exercise, Finnish instructions, symbols, tables and diagrams correspond to the reviewed page key.

**Given** a frozen set of 20 distinct legible pages in both formats
**When** a reviewer compares the first extraction for each format against the key
**Then** at least 19 of 20 pages pass independently for photographs and PDFs, counting uncertain, missing and failed results as failures
**And** each passing page matches printed reference, instruction meaning, mathematics and required visual relationships. Save first-pass scores separately from corrections.

**Given** external recognition or indexing is needed
**When** the provider adapter prepares a request
**Then** each task requires its own current permission and sends only the selected source material needed for that task
**And** an unavailable or unapproved provider leaves the original intact with an actionable status and zero unauthorised dispatches.

_References — FR07, FR10 · NFR10, NFR15, NFR17, NFR23 · DR05–06, DR14 · TS01 · UX-DR29, 68, 211 · DM02–03_

### Story 2.7: Identify missing, duplicate and uncertain pages

As a parent,
I want the review grid to identify exactly what needs attention,
So that I can repair a book without checking every page again.

**Acceptance Criteria:**

**Given** a parent-declared continuous range of 42–49 missing page 45 and a separate intentionally nonconsecutive selection
**When** the system compares recognised pages with each expected selection
**Then** it identifies 45 as missing in the first case
**And** it does not invent a missing-page error for intentionally omitted pages.

**Given** an identical image submitted twice and two different images claiming the same printed number
**When** duplicate detection runs
**Then** both cases offer review without silently overwriting an accepted page
**And** conflicting candidates cannot become newly eligible until resolved.

**Given** deliberately blurred text, a cropped diagram or an unreadable denominator
**When** the parent opens the review grid
**Then** each case identifies the affected thumbnail and uncertain region with a text explanation and correction or recapture action
**And** unresolved content stays out of the verified-source selection service and learning retrieval.

_References — FR10–11 · NFR15, NFR18 · DR15 · UX-DR5, 29, 68, 188, 212, 240, 246 · architecture AV15_

### Story 2.8: Correct and verify an individual source page

As a parent,
I want to compare each candidate with its original and approve corrections,
So that only checked material can be used for learning.

**Acceptance Criteria:**

**Given** pages 42–49 with page 45 unreadable
**When** Alex retakes only page 45 and reviews the replacement
**Then** pages 42–44 and 46–49 retain their existing IDs, order and verification states
**And** the replacement remains pending until Alex explicitly confirms it.

**Given** a misread printed number, section or fraction with a legible original
**When** Alex corrects the recognised content and verifies the page
**Then** the original is preserved and the corrected revision survives reload
**And** the assignment-source selection contract returns the verified reference and revision. Unresolved pages and superseded revisions are excluded.

**Given** two parent views of the same revision
**When** one changes the source and the other submits stale approval
**Then** the outdated approval is rejected and the latest candidate is shown for review
**And** dependent material for the changed source is invalidated before it can be used again.

_References — FR08, FR11–12 · NFR17–18 · DR08, DR14–15 · UX-DR5, 29, 68, 188, 212, 248 · architecture AV15_

### Story 2.9: Expand a verified book and find pages across sessions

As a parent,
I want to add pages later and find verified material by printed number or section,
So that I can reuse the same book for future assignments.

**Acceptance Criteria:**

**Given** an existing verified book and a new batch of pages
**When** Alex adds the batch, checks it and returns after a restart
**Then** the same book contains both batches, with existing page IDs, corrections and source references preserved
**And** a failed addition leaves the previous verified set usable.

**Given** verified and pending pages sharing a section name
**When** Alex searches by printed page or section, opens a result and returns
**Then** the shelf retains its filters and identifies each result’s verification status
**And** only verified pages appear in the reusable learning selection. Search results and counts reveal no unauthorised book.

**Given** two reviewed pilot pages supplied as phone photographs and as equivalent PDF pages in isolated test books
**When** Alex verifies and reopens all four representations
**Then** each resolves to the correct printed page and original with matching text, mathematics and diagrams
**And** the test records both formats separately from the 20-page recognition benchmark. Removing the guardian link denies further access to results, previews and original files.

_References — FR07–09, FR12–13 · SC03 · NFR08, NFR15, NFR17, NFR21 · UX-DR5, 217, 219, 221–222 · UJ02_

## Epic 3: Parent-Controlled Learning Assignments

Alex can turn verified Grade 4 mathematics material into an assignment for Emma. He controls the source, objective, deadline, mastery target and daily time policy. Emma can find the published assignment and inspect the permitted original material. UJ03 covers FR14–20.

**Delivery boundary.** Use Epic 1 identity and guardian permissions and Epic 2 verified source revisions. Do not expose a draft to a learner. Before publication exists, exercise the scope and time services with synthetic assignment contexts and a controlled clock. Test them again through published assignments in this epic. Later stories must rerun those same cases through real exercise, tutoring, replay and assessment paths. A contract test alone cannot establish pilot readiness.

**Shared acceptance conditions.** Apply AR01–07, AR10, AR12–14 and NFR08–14, NFR21–30 where applicable. Enforce current authority, child link and operation grants on every call. Reject unauthorised direct IDs and preserve sibling isolation. Reuse workspace components, typed clients and protected storage. Test affected forms with keyboard, touch, accessible errors, Finnish labels and both layouts. Use synthetic data, versioned changes only as needed and reversible upgrade checks. No schema or dependency changes are authorised by this draft.

**Approved assignment policies.** Ask for a time mode when no parent preference is saved. Show overdue status after the deadline without automatically locking the assignment. When multiple assignments exist, this batch enforces each configured assignment allowance across devices. A household-wide cap shared across assignments would require a separate decision.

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

### Integration checks for later epics

Epic 3 ends at published assignment details and authorised source inspection. Epic 4 adds interactive exercise delivery and actual answer recovery. Epic 5 verifies scope in progressive help and Epic 6 verifies the configured target against assessed evidence. Repeat SC10 and SC12 across those paths before the student pilot. The only approved Epic 3 scope is Finnish Grade 4 mathematics.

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

**Given** a synthetic session with two completed exercises and one remaining, including a Finnish prompt viewed in English
**When** Emma finishes and reopens the summary after reconnecting
**Then** the summary still shows two completed and one remaining with the correct next permitted action
**And** the translation adds no attempts or mathematical help. The [family pilot release check](prd.md#pilot-verification-checklist) remains pending.

_References — FR21–23, FR26–28, FR46 · NFR24–26, NFR28 · SC12 · UX-DR43, 46–47, 66, 92, 100, 110, 112, 119, 134–135, 141–142, 150–154, 165–176, 206, 209, 223–250, 251, 254–257, 259_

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

## Epic 6: Knowledge Mastery and Retention

Emma can see what she demonstrated, what still needs evidence and when to review. UJ05–06 build on Epics 4–5. Keep the existing Mastery Path score intact. Evaluate the [school rubric](prd.md#five-mastery-levels) per objective and rule version. Each level requires all earlier levels. Delayed evidence may be tested with a controlled clock before a live pilot.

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

**Given** two correct first responses A and B in one observed session with only translation in the app
**When** the linked parent records teaching before A and no teaching before B using the opaque IDs from the authorised parent evaluation view on the local sheet
**Then** A is assisted and B independent, yielding exactly one independent success
**And** replaying either record leaves both outcomes and counts unchanged. Teaching after B does not change B.

**Given** an observed first response with no known mathematical assistance
**When** the observation is missing, unsure or conflicting
**Then** independence remains unresolved with zero independent credit and no improvement XP
**And** an unauthorised or mismatched report is rejected without changing evidence. A negative report cannot override a recorded hint.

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

**Given** a synthetic eligible objective, a controlled clock and a configured two- or three-day pilot delay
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
**And** the early check cannot substitute for the Level 5 seven-day check. Record SC06 separately in the [family pilot](prd.md#pilot-verification-checklist).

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

## Epic 8: Motivation and Meaningful Achievements

Emma receives truthful encouragement for demonstrated progress. UJ04–05 build on Epics 4–6 and work without Epic 7. Apply the [pilot rewards](prd.md#engagement-and-motivation) once per learner and objective. Delayed recall receives feedback only.

**Shared acceptance conditions.** Apply the approved school access, retention, time and verified-source policies at every read, write, dispatch and replay. Use synthetic fixtures, controlled clocks and stubbed providers for automation. Introduce only records needed by each story. Verify affected migrations and rollback on isolated copies, regression-test existing functionality and check both layouts, themes, Finnish copy, touch and keyboard access. Record real pilot results separately.

### Story 8.1: Earn XP once for a demonstrated improvement

As a learner,
I want my first independent success after supported practice to count once,
So that I can recognise my progress even when a connection fails.

**Acceptance Criteria:**

**Given** an assisted success followed by the first correct, independent initial answer on a distinct comparable problem for that objective
**When** the qualifying improvement is confirmed
**Then** the server records 10 XP once for that learner and objective with the qualifying evidence reference
**And** a translated instruction alone preserves independence and elapsed screen time alone earns nothing.

**Given** two devices retry the same qualifying submission after a lost acknowledgement
**When** the result is reconciled and replayed
**Then** one attempt, one applicable mastery update and one XP award remain
**And** a starting balance of 20 XP rises to 30 XP and stays there after replay, restart and a second qualifying pair for the same objective. No other account changes.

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
**Then** one “Perustelin korjaukseni” badge names the objective and explains the correction in Finnish without adding XP
**And** the label remains understandable without colour and is announced by a screen reader.

**Given** a correction without supporting reasoning or an unresolved assessment
**When** the same badge rule runs
**Then** no explained-correction badge is granted
**And** a later validated explanation in words or a drawing qualifies once. Replay and a second explained puzzle on the same objective leave exactly one badge for this learner and objective.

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
