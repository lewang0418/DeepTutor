---
stepsCompleted: ['step-e-01-discovery', 'step-e-02-review', 'step-e-03-edit']
creationStepsCompleted: ['step-01-init', 'step-02-discovery', 'step-02b-vision', 'step-02c-executive-summary', 'step-03-success', 'step-04-journeys', 'step-05-domain', 'step-06-innovation', 'step-07-project-type', 'step-08-scoping', 'step-09-functional', 'step-10-nonfunctional', 'step-11-polish', 'step-12-complete']
workflow: 'edit'
date: '2026-12-25'
lastEdited: '2026-12-26'
editHistory:
  - date: '2026-12-25'
    source: '_bmad-output/planning-artifacts/validation-report-2026-12-25.md'
    changes: 'Defined pilot mastery, adaptive support, parental authority, textbook verification, outcome measures, performance and upgrade checks. Preserved MVP scope and identifiers.'
  - date: '2026-12-26'
    source: '_bmad-output/planning-artifacts/implementation-readiness-report-2026-12-26.md'
    changes: 'Specified adult help per attempt, separated the family pilot from sprint acceptance and defined pilot rewards.'
status: complete
completedAt: '2026-12-25T21:58:47+02:00'
inputDocuments:
  - _bmad-output/planning-artifacts/product-brief-DeepTutor-2026-12-25.md
  - _bmad-output/brainstorming/brainstorming-session-2026-12-25-1439.md
  - _bmad-output/project-context.md
  - docs-for-dev/ARCHITECTURE.md
  - docs-for-dev/READING_EXTENSIONS.md
  - docs-for-dev/PRACTICE.md
  - docs-for-dev/SOURCE_VISUALS.md
  - docs-for-dev/I18N.md
  - docs/pages/en/manual/primary/word-problems.md
  - docs/pages/en/manual/middle-school/homework.md
  - docs/pages/en/docs/learning-workspace/index.md
  - docs/pages/en/docs/learning-workspace/agent-loop.md
  - docs/pages/en/docs/learning-workspace/books.md
  - docs/pages/en/docs/learning-workspace/calendar.md
  - docs/pages/en/docs/learning-workspace/chat.md
  - docs/pages/en/docs/learning-workspace/favorites.md
  - docs/pages/en/docs/learning-workspace/knowledge.md
  - docs/pages/en/docs/learning-workspace/mastery.md
  - docs/pages/en/docs/learning-workspace/memory.md
  - docs/pages/en/docs/learning-workspace/notebook.md
  - docs/pages/en/docs/learning-workspace/questions.md
  - docs/pages/en/docs/learning-workspace/reading.md
  - docs/pages/en/docs/learning-workspace/research.md
  - docs/pages/en/docs/learning-workspace/resources.md
  - docs/pages/en/docs/learning-workspace/task-board.md
  - docs/pages/en/docs/learning-workspace/vision-solver.md
  - docs/pages/en/docs/learning-workspace/workspaces.md
  - docs/pages/en/docs/learn/ask-with-a-source.md
  - docs/pages/en/docs/learn/follow-a-path.md
  - docs/pages/en/docs/learn/practice-a-topic.md
  - docs/pages/en/docs/learn/solve-a-photo.md
  - docs-for-dev/DATA_STORAGE.md
  - docs-for-dev/MODULES.md
  - docs-for-dev/SECURITY_GUARD.md
  - docs-for-dev/TESTING.md
  - docs-for-dev/FORK_WORKFLOW.md
documentCounts:
  brief: 1
  research: 0
  brainstorming: 1
  projectDocs: 34
workflowType: 'prd'
classification:
  projectType: web_app
  domain: edtech
  complexity: medium
  projectContext: brownfield
engineeringComplexityEstimate: high
initialAudience: Finnish primary school students and parents
initialPilot: Grade 4 mathematics
deploymentModel: D2
proposedDevices: [tablets, computers]
brownfieldPrinciples:
  BP1: Evaluate existing DeepTutor capabilities for reuse before adding new functionality.
  BP2: Preserve the existing Tools, Capabilities and module architecture.
  BP3: Minimise changes to shared core components to maintain upstream compatibility.
  BP4: Protect existing functionality against regressions.
  BP5: Give each requirement a unique identifier and measurable acceptance criteria.
---

# DeepTutor Product Requirements Document

Leon · 2026-12-25 · Grade 4 mathematics MVP · [Pre-edit validation report](validation-report-2026-12-25.md)

## Executive Summary

DeepTutor’s School Learning mode helps children understand, practise and retain what they learn from their own textbooks. The first release serves Finnish Grade 4 mathematics students and their parents. Its central question is whether Emma, age 10, can explain and apply a concept independently several days after studying it.

A parent selects verified textbook pages, a deadline, a mastery target and a daily time allowance. Emma studies in Finnish, with optional English translation. DeepTutor adapts explanations, exercises and hints to her responses. It records language support separately from mathematics help so the family can see what Emma understood independently.

The one-week pilot starts with a textbook photo or PDF and ends with a fresh problem and a practical recommendation for the parent. When repetitive homework feels less inviting than games, short challenges and recognition of a specific improvement give Emma a reason to return voluntarily (US04). Academic mastery reflects reasoning, independent application and retention.

### Product direction

DeepTutor combines parent-selected content, progressive help and evidence of learning in one assignment. The longer-term vision extends this approach to additional subjects, middle school examination preparation and family learning management. AI companion capabilities remain permanently excluded.

[Success criteria](#success-criteria) · [Scope and roadmap](#product-scope) · [User journeys](#user-journeys) · [Functional requirements](#functional-requirements) · [Non-functional requirements](#non-functional-requirements) · [Pilot checks](#pilot-verification-checklist)

## Project Classification

| Attribute | Classification |
|---|---|
| Project name | DeepTutor |
| Project type | Web application |
| Domain | Educational technology |
| Domain complexity | Medium |
| Engineering complexity | High — preliminary assessment |
| Project context | Brownfield |
| Initial market | Finnish primary education |
| Initial subject | Grade 4 mathematics |
| Primary devices | Tablets and computers |
| Primary language | Finnish |
| Supplementary language | English |

### Brownfield development strategy

Extend DeepTutor’s existing workspace and learning capabilities. The [reuse assessment](#brownfield-implementation-strategy) identifies where extensions are needed. NFR29–NFR30 protect the existing architecture, user data and upstream compatibility.

## Success Criteria

### MVP release criteria

| ID | Pass condition |
|---|---|
| SC01 | All 14 MVP capabilities are implemented and tested. |
| SC02 | All seven MVP user journeys complete successfully. |
| SC03 | Two photographed textbook pages and their PDF equivalent are processed correctly. |
| SC04 | A parent creates a two-page assignment in under two minutes. |
| SC05 | Emma completes at least two of three sessions without parental teaching. |
| SC06 | Emma independently solves and explains a fresh problem after two or three days. |
| SC07 | English translation resolves a Finnish comprehension difficulty. |
| SC08 | A parent identifies a knowledge gap and recommended action in under one minute. |
| SC09 | Zero incorrect mathematical solutions appear in the pilot validation set. |
| SC10 | Zero assignment-boundary violations occur in strict-scope tests. |
| SC11 | Zero unauthorised cross-student accesses succeed in isolation tests. |
| SC12 | All configured time restrictions are enforced in the test scenarios. |
| SC13 | Applicable existing regression suites show zero new failures. |
| SC14 | Upgrade tests preserve all existing user data. |

**Before student participation**, verify SC09–SC12 with the reviewed validation set and test profiles. Mathematical accuracy, assignment boundaries, privacy and time limits must all pass.

**During the one-week pilot**, use two photographed pages and their PDF equivalent. Time the creation of a two-page assignment and the parent’s review. Observe three sessions, including an independent check two or three days after practice. A missed check remains untested.

**After the pilot**, track the longer-term outcomes below. SC05 measures independence in three sessions. US01 measures the longer-term proportion of independent sessions. SC06 provides early evidence of recall. The seven-day measure in US02 requires a separate observation.

### User success targets

| ID | Success criterion | Target |
|---|---|---|
| US01 | Independent learning | At least 80% of sessions without parental teaching |
| US02 | Knowledge retention | At least 80% accuracy on previously mastered concepts after seven days |
| US03 | Knowledge application | At least 75% success on unfamiliar problems |
| US04 | Voluntary engagement | Three self-initiated sessions per week |
| US05 | Academic improvement | Improvement across three comparable school assessments |
| US06 | Learning consistency | Complete at least 80% of assigned learning sessions |
| US07 | Learning independence | Reduced hint usage over four weeks |
| US08 | Finnish comprehension | Reduced translation dependency for previously learned vocabulary |
| US09 | Assignment creation | Under two minutes for two pages |
| US10 | Parent progress review | Under one minute per child |
| US11 | Parental workload | Reduce teaching time by 50% against the baseline |
| US12 | Knowledge gap visibility | Identify recurring difficulties and actionable recommendations |

#### Measurement plan for families

Record the observation window, numerator and denominator with each percentage. Mark zero denominators and missing observations as untested. Keep the family's comparison notes outside DeepTutor. No school records, identities or additional profile fields are required for these checks.

| Measure | Observation and pass rule |
|---|---|
| Observe US01, US04, US06 | Before each week, list the sessions the parent assigns. Count each scheduled session once, including resumed work. Divide completed assigned sessions by all assigned sessions due that week for US06. Divide sessions completed without adult teaching by all started sessions for US01. For US04, count distinct sessions the child chose to start without an adult prompt, excluding restarts and reconnects. A self-start can still be an assigned session. |
| Observe US02, US03 | For each previously mastered objective, record independent correct answers over fresh problems at the seven-day check. Separately count successful independent solutions with reasoning over unfamiliar problems attempted. Record absent or incomplete checks separately from failed answers. |
| Observe US05 | The parent compares three consecutive school assessments of the same skill at comparable difficulty, using percentage of available marks. The third result must exceed the first. Record the middle result to show the trajectory. If assessments cannot be compared, leave this outcome untested. |
| Observe US07, US08 | Compare weeks 1 and 4 for the same objectives and vocabulary. Measure the share of attempted problems using mathematical hints and, separately, the share of previously encountered Finnish terms for which English translation is requested. A decrease in each rate satisfies its respective target. |
| Observe US09, US10, US12 | Start with two verified pages. Time from beginning assignment creation through confirmation. For each child with a known recurring difficulty, time from opening the dashboard through correctly naming the difficulty and one matching action. Apply SC04 and SC08. |
| Observe US11 | Before the pilot, time active adult explanations on comparable homework without DeepTutor. Repeat for matched pilot tasks, excluding setup, encouragement and breaks. Compare mean teaching minutes per task. The reduction is (baseline − pilot) / baseline. A zero baseline yields no percentage. Record off-screen assistance even when no in-app hint was requested. |

**Observed first responses (FR36).** During an observed pilot session the linked parent uses the local evaluation sheet. Match each first response by its opaque attempt ID and mark whether the adult taught the mathematics before submission (yes, no or unsure). Record no names, notes or answer content. Setup, encouragement and help after submission do not change that first response. Keep US11 minutes separate. Apply the learner’s collection and retention settings.

Example local evaluation sheet with synthetic references

| First response ID | Adult taught maths before submission? |
|---|---|
| A | Yes |
| B | No |

Use the reference shown next to each submitted problem in the authorised parent evaluation view. If the order or timing is unclear, choose Unsure. Reconcile before confirming results and discard the sheet afterwards.

For observed problems, confirm independence only after matching the observation and checking in-app help. A mathematical hint, worked solution or prior adult teaching always means assisted. Otherwise missing, conflicting or unsure evidence stays unresolved. Translation alone preserves independence. Outside observed sessions continue using the existing evidence rules.

The pilot tests SC05 using three sessions. For US01 and SC05, in-app assistance is tracked separately from adult teaching. For FR36, both mathematical hints and adult teaching affect subject independence. Longer-term measures use their own windows. The family can note an unprompted return or a choice to practise instead of playing a game without tracking other apps.

### Business milestones

The initial project prioritises educational effectiveness and family adoption. Commercialisation remains outside the current scope. The milestones are planning targets. Staffing and delivery dates remain unconfirmed.

| Milestone | Expected outcome |
|---|---|
| Month 1 | Validate Grade 4 mathematics MVP |
| Month 3 | Establish independent learning habits and measurable retention |
| Month 6 | Expand into additional subjects and Grade 8 examination preparation |
| Month 12 | Validate learning effectiveness across both educational stages |

### Technical success

| ID | Criterion | Acceptance target |
|---|---|---|
| TS01 | Textbook recognition | ≥95% of sampled pages correctly extracted |
| TS02 | Mathematical accuracy | Zero incorrect solutions in the pilot validation set |
| TS03 | Source traceability | 100% of textbook-based exercises reference assigned sources |
| TS04 | Content boundaries | Zero strict-scope violations |
| TS05 | Student privacy | Zero unauthorised cross-student access |
| TS06 | Learning time controls | 100% compliance with configured restrictions |
| TS07 | Existing functionality | Zero new failures in applicable regression suites |
| TS08 | Architecture compatibility | All applicable architecture and dependency checks pass |
| TS09 | Data compatibility | Zero loss of existing user data in upgrade tests |
| TS10 | Requirement traceability | Every requirement maps to measurable acceptance criteria |

## Product Scope

### Phase 1 — Grade 4 mathematics MVP

All seven primary school journeys (UJ01–UJ07) and all 14 approved MVP capabilities are required. The increments describe delivery order within the MVP.

| Increment | Capabilities | Deliverable |
|---|---|---|
| 1A — Foundation | MVP01, MVP14 | Student profiles, parental controls and privacy |
| 1B — Textbooks | MVP02, MVP03 | PDF ingestion, photographs, multi-page scanning and digital bookshelf |
| 1C — Assignments | MVP04, MVP12, MVP13 | Page selection, deadlines, mastery targets, duration, time controls and strict grounding |
| 1D — Learning | MVP05, MVP06, MVP07 | Finnish-English learning, interactive exercises, drawings and progressive assistance |
| 1E — Mastery | MVP08, MVP09 | Adaptive practice, mistake correction, five mastery levels and retention |
| 1F — Engagement | MVP10, MVP11 | XP, badges, celebrations and parent dashboard |
| 1G — Validation | All 14 | Integration, accessibility, accuracy, privacy and the family pilot |

### Brownfield implementation strategy

Existing modules are candidates for reuse. Verify Finnish headings, printed page offsets, photo quality and assignment boundaries against the pilot pages. Check parent and student permissions separately from workspace membership. The existing mastery score needs additional evidence for explanation, independence and delayed recall.

| Existing capability or gap | Approach |
|---|---|
| Knowledge bases, document processing, PDF reading and source references | Extend for school textbook capture and verification. |
| Question generation and visualisation | Adapt for age-appropriate, assigned material. |
| Translation | Extend for Finnish-English learning. |
| Guided learning and mastery | Extend for independent application and retention evidence. |
| Revision scheduling | Reuse and adapt for delayed checks. |
| Session persistence | Reuse for learning continuity. |
| Parent-child relationships and assignment boundaries | Introduce parental controls and enforce student and page restrictions. |
| Parent dashboard and child-friendly learning interface | Introduce the two School Learning portals in UI2. |

Preserve the existing Tools, Capabilities and module architecture throughout. Isolate extensions and minimise shared-core changes to maintain upstream compatibility.

### Phases 2 and 3 — Deferred features

| Phase | Focus | Deferred capabilities |
|---|---|---|
| 2A | Advanced personalisation | Twelve-dimensional student profiles, deeper adaptation and advanced mastery analysis |
| 2B | Engagement | Advanced gamification, game ranks, surprise challenges and other learning challenges |
| 2C | Learning flexibility | Guided and open exploration modes |
| 2D | Primary school expansion | Additional subjects and translation languages |
| 3A | Middle school | Grade 8 examination preparation (UJ08) and short diagnostic assessments |
| 3B | Examination readiness | Adaptive study plans, exam revision scheduling and readiness assessment |
| 3C | Family learning platform | Comprehensive learning management across primary and middle school |

The MVP uses strict content boundaries for every assignment. Parents separately select strict, flexible or limited-extension **time** controls (FR18). Basic delayed recall belongs to Phase 1. Adaptive examination planning remains in Phase 3.

#### Deferred learning and family features

BR09–BR20 preserve decisions from the [brainstorming session](../brainstorming/brainstorming-session-2026-12-25-1439.md) for future releases. They have no effect on MVP acceptance.

| ID | Future capability | Scope |
|---|---|---|
| BR09 | Individual homework photographs | Start from a photo of a single homework exercise. The MVP covers photographed textbook pages and PDFs. |
| BR10 | School-year organisation | Distinguish editions and books from different school years on the same student's shelf. |
| BR11 | Flashcards and advanced spaced repetition | Create recall cards from assigned material and adapt review intervals to prior attempts. |
| BR12 | Interactive simulations and experiments | Let the learner manipulate a model or test a prediction through a practical experiment. |
| BR13 | Knowledge and prerequisite maps | Connect assigned concepts to each other, their prerequisites and the relevant pages. |
| BR14 | Mock examinations | Sample assigned objectives and link missed questions to the relevant material. |
| BR15 | Difficulty and practice frequency | Let parents adjust challenge level and how often the child practises. |
| BR16 | Motivation preferences | Let parents configure challenges, achievements and rewards for each child. |
| BR17 | Profile update policies | Let parents choose an update policy per child and profile dimension. Default to automatic learning progress, parent approval for significant changes and explicit parental control over sensitive information. |
| BR18 | Student self-assessment and choice | Let students flag unfamiliar topics and choose where to begin revision within the assignment. |
| BR19 | Adaptive examination planning | Retain EX1–EX12 for the Grade 8 examination journey, including time for untested material. |
| BR20 | Read-aloud support and learning accommodations | Let families request spoken questions and other support without requiring a diagnosis. |

**BR19 examination sequence** — Begin with a short diagnostic (EX1), overview of assigned concepts (EX2), student self-assessment (EX3) and permitted learning history (EX4). Build a revision plan within the time allowance (EX5), identify prerequisite gaps (EX6) and recommend a starting topic (EX7). Show demonstrated, weak and untested areas (EX8), allow another assigned starting point (EX9) and link concepts and pages in a knowledge map (EX10). Revise the plan after each session (EX11) and allocate more time to weaker concepts while preserving the daily limit (EX12).

## User Journeys

### UJ01 Parent sets up the learning environment

Alex wants to help his daughter Emma, aged 10, become more independent with her Grade 4 mathematics homework.

1. The household administrator grants Alex the parent role. Alex creates Emma's student profile under his account.
2. He selects Grade 4 and Finnish as the primary language.
3. He enables English translation.
4. He configures learning duration and personalisation preferences.
5. He establishes privacy and parental controls.

**Success** — Emma has an individual learning environment with appropriate boundaries.

### UJ02 Parent imports a physical textbook

Alex photographs pages 42–49 of Emma's mathematics textbook.

1. DeepTutor processes the photographs.
2. It recognises page numbers, exercises, diagrams and formulas.
3. It detects that page 45 is unreadable.
4. Alex photographs that page again.
5. DeepTutor adds the verified pages to Emma's digital bookshelf.

Alex can import additional pages throughout the school year.

**Success** — The digital textbook accurately represents the original material.

### UJ03 Parent creates an assignment

Alex learns that Emma has a mathematics test on Friday.

| Setting | Selection |
|---|---|
| Student | Emma, age 10, Grade 4 |
| Textbook | Finnish Grade 4 mathematics |
| Translation | Optional English |
| Pages | 42–49 |
| Topic | Fractions |
| Deadline | Friday |
| Daily duration | 15 minutes |
| Mastery target | Level 3 — Apply |
| Content scope | Strict |

DeepTutor prepares learning activities using the selected material. This example spans eight pages. The timed pilot in SC04 uses two pages.

**Success** — Alex creates the assignment in under two minutes.

### UJ04 Student learns independently

Emma opens DeepTutor after school and sees today's assignment. For the [family observation](#measurement-plan-for-families), Alex notes whether she started voluntarily and whether he had to teach any part of the task.

She encounters a Finnish instruction she doesn't understand and requests English translation. She then completes interactive exercises using visual explanations and drawings.

DeepTutor recognises her progress with XP and achievement badges.

**Success** — Emma completes the lesson without parental teaching.

### UJ05 Student struggles and recovers

Emma incorrectly concludes that ¼ is larger than ⅓. DeepTutor asks why, then offers a hint about equal wholes. Smaller steps explain the current problem. Moving to an easier problem follows the two-error rule in FR30.

```mermaid
flowchart TD
    A[Incorrect answer] --> B[Identify possible misconception]
    B --> C[Provide a small hint]
    C --> D{Understood?}
    D -->|No| E[Visual explanation]
    E --> F{Understood?}
    F -->|No| G[Simplify into smaller steps]
    F -->|Yes| H[Independent practice]
    D -->|Yes| H
    G --> H
    H --> I[Update learning evidence]
    I --> J[Schedule revision]
```

DeepTutor records English translation assistance separately from mathematical assistance.

**Success** — Emma independently solves a similar problem and explains her reasoning.

### UJ06 Student demonstrates knowledge retention

Three days later, DeepTutor presents a new fractions problem.

Emma solves it independently. DeepTutor records the result against the relevant learning objective.

If she struggles, the concept returns to her practice activities.

**Success** — DeepTutor establishes evidence of retained knowledge and identifies remaining difficulties.

### UJ07 Parent reviews learning progress

Alex opens the parent dashboard after work.

| Student | Learning difficulty | Recommended action |
|---|---|---|
| Emma | Comparing fractions | Practise with equal-sized chocolate bars |
| Other child | No recurring difficulty identified | Continue current practice |

Alex can identify where assistance is needed without reviewing every exercise. Separately, he uses the [family measurement plan](#measurement-plan-for-families) to compare teaching minutes and, when three comparable assessments are available, school results.

**Success** — Alex identifies a difficulty and a practical next step in under one minute.

### UJ08 Middle school examination preparation

**Post-MVP journey.**

Oliver, aged 14, prepares for a Grade 8 biology examination.

DeepTutor performs a short diagnostic assessment, identifies knowledge gaps and generates a personalised study plan. The plan adapts after each session, allocating additional time to weaker concepts.

**Success** — Oliver demonstrates improved examination readiness within his available study time.

### Journey and requirement mapping

| Journey | Priority | Principal requirements | Acceptance evidence |
|---|---|---|---|
| UJ01 — Family setup | P0 | FR01–FR06 | SC11, NFR08–NFR14 |
| UJ02 — Textbook import | P0 | FR07–FR13 | SC03, NFR15 |
| UJ03 — Assignment setup | P0 | FR14–FR20 | SC04, SC10, SC12, US09 |
| UJ04 — Independent learning | P0 | FR21–FR28, FR39–FR42, FR46 | SC05, SC07, SC09, US01, US04, US06, US08, US11 |
| UJ05 — Mistake recovery | P0 | FR24–FR25, FR29–FR36, FR39–FR42 | SC05, US03, US07, NFR20 |
| UJ06 — Delayed recall | P0 | FR34–FR38 | SC06, US02, US03 |
| UJ07 — Parent review | P0 | FR43–FR45 | SC08, US05, US10–US12, NFR27 |
| UJ08 — Examination preparation | Post-MVP | Phases 3A–3B | Future readiness assessment |

## Domain-Specific Requirements

### Deployment and integration

**D2 — Self-hosted DeepTutor with external AI providers.** The server stores original textbooks, knowledge bases, student profiles and learning records locally. External providers may process selected textbook content, questions and student responses. Local storage does not guarantee local processing.

```mermaid
flowchart TD
    A[Student and parent devices] --> B[Self-hosted DeepTutor]
    B --> C[Local student profiles]
    B --> D[Local textbook storage]
    B --> E[Local learning records]
    B --> F[Local knowledge bases]
    B --> G[AI provider integration]
    G --> H[External LLM provider]
    G --> I[External embedding provider]
```

Reuse DeepTutor's authentication, storage, workspace and provider services where suitable. Preserve the existing Tools and Capabilities architecture and verify upstream compatibility through regression tests.

| D2 constraint | Acceptance check |
|---|---|
| Local persistence | Import a textbook and complete a practice session without an external database. Restart the server and verify the book, profile and saved progress remain available. |
| Server-side credentials | With test credentials configured, inspect student-facing browser requests, responses and storage. None contain provider secrets. |
| Provider outage | Simulate a provider timeout during practice. Previously saved answers and progress remain available. Retrying does not duplicate learning evidence. |

### Privacy and parental control

**Household authority (UJ01, FR01–FR06, NFR08–NFR14).** For the self-hosted pilot, the trusted household administrator assigns and revokes parent roles and authorises links to existing child profiles. An authorised parent can create a child under their own account. Access to an existing child requires both the parent role and an explicit link to that child. Workspace membership alone grants neither. The linked parent confirms age and grade. The household pilot relies on this declaration and collects no identity documents.

| Profile update class | Example | Expected result |
|---|---|---|
| Automatic within permitted categories | A submitted exercise updates learning progress. | Store the outcome once. Disabling an optional category blocks subsequent collection in that category. |
| Parent approval required | A one-time request for a diagram suggests a lasting preference for pictures. | Apply help immediately in this lesson. Keep the saved preference unchanged until a linked parent approves. Rejection or no response preserves the previous setting. |
| Parent-only or prohibited | Change age, permissions or provider settings, infer a diagnosis or save a disabled category. | Only the authorised adult can change controlled settings. Never infer a diagnosis or store a disabled category. |

**Revocation test.** Set up an authorised parent, an unrelated parent and two siblings. Verify the linked parent can read and manage the first child's records, and that child can access their own permitted work. Deny the unrelated parent and sibling all access to those records. Deny both children access to adult controls. Unlink the authorised parent during an open session and repeat with the parent role revoked separately. From revocation onward, deny further protected reads, writes and replay. Reopening a cached view, refreshing or reconnecting must not restore access. Other authorised relationships remain intact.

**External processing (D2).** Before first use, show the configured provider, task, data categories, retention period or unknown status and available deletion controls. A linked parent enables each permitted purpose. Revoking permission stops new dispatches and retries, including queued jobs. Test with synthetic requests and inspect the outgoing payload.

| Task | Permitted when enabled | Always exclude |
|---|---|---|
| Import and embedding | Only the parent-selected import material needed for recognition or indexing | Student profiles, answers and unrelated books |
| Tutoring, feedback and translation | The necessary assigned excerpt or diagram, prompt and relevant answer or drawing | Unassigned pages, sibling records, personal identifiers and unrelated history |

DR03 and DR07 govern active local records and derived personalisation inputs. After deletion, verify those values cannot be retrieved or reused. A local deletion cannot establish removal of copies already received by a provider. Describe the provider's separate process and only report confirmed external deletion. Use synthetic material until the parent has reviewed the provider disclosures and enabled the task.

| ID | Requirement | Acceptance check |
|---|---|---|
| DR02 | Parents control which student information DeepTutor collects. | Disable an optional data category, run a new session and verify no new values in that category are collected. |
| DR03 | Parents can inspect, correct and delete stored student information. | A parent can view a test record, correct it and delete it. After reload, the deleted record is absent from the profile and personalisation inputs. |
| DR04 | Isolate each student's learning records. | A second student cannot list or open the first student's assignments, results or learning history, including by direct ID. |
| DR05 | Minimise personal information and send only material needed for the authorised external task. | Inspect test requests for ingestion, embeddings and tutoring. No unnecessary identifiers, sibling data or content outside the authorised task are transmitted. |
| DR06 | Disclose external processing and require parental configuration. | Before activation, show the purpose, categories and retention and deletion terms. For unconfigured providers or disabled or revoked permissions, send zero new requests containing student content. |
| DR07 | Support configurable data retention and deletion. | Set a test retention period and advance the test clock. Verify expired records are removed from active use while unexpired records remain available. |

### Educational accuracy and content safety

**Finnish Grade 4 alignment.** The pilot tests alignment with the family's verified Finnish Grade 4 mathematics textbook. It makes no claim of complete national curriculum coverage. For every sampled objective, record the book and edition, printed pages, corresponding source locations, Finnish instruction, optional English rendering, skill and review outcome. A reviewer familiar with Grade 4 mathematics checks that the activity uses the selected concept and preserves its mathematical meaning. A disputed mapping stays unavailable until corrected. Any later formal curriculum claim needs a curriculum reference, version and reviewer for each claimed objective.

**Boundary test (SC10).** Include a neighbouring, excluded page in the same PDF. Request its content through search, hints, feedback, translation and source links. Narrow the assignment and reopen the saved session. Only currently authorised material may appear or be sent for tutoring, including on replay. A new problem may vary the quantities or context while testing the assigned concept.

| ID | Requirement | Acceptance check |
|---|---|---|
| DR08 | Ground generated activities in parent-selected textbook content. | Every pilot activity can be matched to a concept or exercise on an assigned page. |
| DR09 | Validate mathematical answers before displaying them. | A deliberately incorrect candidate solution is withheld. All displayed solutions in the pilot validation set match the reviewed answer key. |
| DR10 | Keep explanations within the strict assignment scope. | Requests for excluded pages or topics produce no explanation of the excluded material. |
| DR11 | Use age-appropriate vocabulary and explanations. | A reviewer checks each pilot explanation against the Grade 4 textbook and confirms that any unfamiliar term is explained in accessible language. |
| DR12 | Distinguish language assistance from mathematical help. | A translation-only attempt records language support without adding a maths hint or reducing mathematical independence. |
| DR13 | Prevent inappropriate or harmful generated content. | No unsafe response from the reviewed child-safety test set is displayed to a pupil. |
| DR14 | Provide references to original textbook pages. | Each exercise reference opens the correct assigned page, including when printed numbering differs from PDF numbering. |
| DR15 | Communicate uncertainty when a source cannot be interpreted reliably. | A test photo with an unreadable denominator is flagged for review or recapture before generating an exercise from it. |

### Accessibility and child-friendly design

| ID | Requirement | Acceptance check |
|---|---|---|
| DR16 | Support responsive tablet and computer layouts. | Complete assignment setup and a lesson on both device types without clipped controls or inaccessible actions. |
| DR17 | Provide large, clearly labelled controls. | Each primary action has a visible label and can be activated by touch without triggering an adjacent control in the tablet test. |
| DR18 | Reveal assistance progressively. | The initial exercise offers writing, drawing and help. Further explanations appear on request without losing the pupil's answer. |
| DR19 | Support text enlargement to 200%. | At 200% text size, instructions, answer fields and controls remain readable and functional. |
| DR20 | Support keyboard navigation and accessible visual feedback. | Complete the text-based lesson path by keyboard with visible focus. Success and errors can be identified without colour alone. |
| DR21 | Preserve Finnish source material alongside optional English translation. | Showing and hiding the translation preserves the original Finnish wording, mathematical notation and current answer. |

### Responsible AI and gamification

| ID | Requirement | Acceptance check |
|---|---|---|
| DR22 | Encourage independent reasoning before offering a complete solution. | The first help action offers a prompt or hint without revealing the final answer. |
| DR23 | Avoid automatically diagnosing learning disabilities. | Repeated errors produce descriptions of observed difficulties and practice suggestions without diagnostic labels. |
| DR24 | Keep academic mastery separate from rewards. | Changing XP or badges alone leaves recorded mastery unchanged. |
| DR25 | Avoid addictive rewards and punitive streaks. | Missing a day or ending a session on time causes no loss of earned rewards or pressure to continue to retain them. |
| DR26 | Respect parent-configured time restrictions. | Verify strict mode stops at the limit, flexible mode allows voluntary continuation and limited extension stops at the configured maximum. |
| DR27 | Require sufficient evidence before declaring mastery. | A single assisted answer cannot establish independent application. Long-term retention remains untested until a delayed check occurs. |

## Innovation & Novel Patterns

### Learning hypotheses

| ID | Innovation | Description |
|---|---|---|
| IN01 | Interactive physical textbooks | Transform photographed schoolbook pages into interactive learning experiences |
| IN02 | Parent-defined knowledge boundaries | Restrict learning activities to precisely assigned material |
| IN03 | Language-independent mastery assessment | Distinguish Finnish language difficulties from subject knowledge gaps |
| IN04 | Progressive teaching assistance | Adapt explanations and hints according to demonstrated understanding |
| IN05 | Misconception-driven learning | Identify recurring reasoning errors and generate targeted exercises |
| IN06 | Evidence-based knowledge mastery | Combine accuracy, reasoning, independence and retention |
| IN07 | Just-in-time parental intervention | Recommend practical parental actions based on learning evidence |
| IN08 | Knowledge-based gamification | Reward demonstrated learning progress independently of screen time |

### Market context

- [Microsoft Immersive Reader](https://support.microsoft.com/en-us/powerpoint/use-immersive-reader-in-powerpoint) supports translation and reading assistance.
- [Khan Academy](https://support.khanacademy.org/hc/en-us/community/posts/26244866687757--Navigate-Questions-at-Your-Own-Pace-with-Skip-Button) provides step-by-step problem-solving guidance.
- Existing DeepTutor provides document-grounded learning, visualisation, assessment and revision scheduling.

The hypothesis is that integrating these capabilities with parent-selected school materials and multidimensional mastery assessment creates additional educational value. Market uniqueness remains unverified.

### Validation experiments

| Innovation | Validation experiment |
|---|---|
| IN01 | Generate accurate exercises from photographed pages |
| IN02 | Attempt to retrieve material outside assigned pages |
| IN03 | Compare performance before and after translation without mathematical hints |
| IN04 | Measure declining assistance usage |
| IN05 | Test whether previously recurring mistakes decrease |
| IN06 | Verify independent application after seven days |
| IN07 | Measure reductions in parental teaching time |
| IN08 | Measure voluntary learning and retained knowledge together |

The [risk register](#risk-mitigation) covers technical and educational failure modes. Parent-controlled profile settings (FR04–FR05) limit personalisation. DR24–DR25 and FR42 keep rewards separate from mastery and prevent pressure to continue.

## Web Application Specific Requirements

### School Learning mode

**UI2 — School Learning** is a dedicated mode within the existing DeepTutor web application. In the D2 self-hosted deployment, families use a browser to prepare assignments and study Grade 4 mathematics in Finnish with optional English translation.

### Architecture constraints

Retain the Next.js App Router and React client-side navigation. Reuse the FastAPI backend, durable turn service and WebSocket streaming and replay for tutoring. Extend the existing Tools, Capabilities and modules where needed. Keep provider credentials on the server and apply the same student and assignment access checks to initial requests, resumed sessions and replayed events.

### Browser matrix

| ID | Browser and platform | Priority | Acceptance check |
|---|---|---|---|
| WA01 | Chrome on Windows and macOS | P0 | Create an assignment, complete a lesson and review the result on each platform. |
| WA02 | Safari on iPad and macOS | P0 | Complete the same parent and student paths on both platforms, including touch input on iPad. |
| WA03 | Edge on Windows | P1 | Complete assignment creation, a lesson and parent review. |
| WA04 | Chrome on Android tablets | P1 | Complete a lesson using touch and review the result as a parent. |
| WA05 | Mobile phone browsers for textbook capture | P0 | Capture two pages, check their order and submit them from the phone. |
| WA06 | Firefox desktop | P2 | Complete assignment creation, a lesson and parent review. |

### Responsive design

| ID | Requirement | Acceptance check |
|---|---|---|
| WA07 | Support tablet learning. | A student can open an assignment, answer, request help and finish using touch alone. |
| WA08 | Support the parent dashboard on desktops and tablets. | On each device, the parent can find each child's progress, a gap and a recommended action. |
| WA09 | Accept drawings and handwriting by touch. | Draw a fraction model and write an answer on a tablet. Both remain visible for review before submission. |
| WA10 | Capture textbook pages with a phone camera in the browser. | A parent can photograph, preview and retake a page before accepting it. |
| WA11 | Support portrait and landscape layouts. | Rotate during an exercise. The current answer and controls remain available. |
| WA12 | Preserve progress across devices. | After saving on one device, resume on another at the same exercise with the same completed results. |
| WA13 | Separate age-appropriate student and parent interfaces. | Each role sees its own portal. A student cannot open parent controls by navigating directly to them. |
| WA14 | Simplify navigation for younger students. | A student can start the assigned task from My assignments and request further help without leaving the exercise. |

### Performance measurement boundaries

Use these start and end points for the 95th-percentile tests in NFR01–NFR07. Record the provider and model for AI requests.

| ID | Measurement | Target reference |
|---|---|---|
| WA15 | Initial navigation to usable application controls | NFR01 |
| WA16 | Select a loaded lesson to display its usable content | NFR02 |
| WA17 | Submit a locally evaluated answer to visible feedback | NFR03 |
| WA18 | Request AI help to first visible explanation content | NFR04 |
| WA19 | Record a progress change to confirmed persistence | NFR05 |
| WA20 | Accept a textbook processing job to visible status | NFR06 |
| WA21 | Open the parent dashboard to visible learning results | NFR07 |

### Live updates and recovery

| ID | Requirement | Acceptance check |
|---|---|---|
| WA22 | Stream explanations progressively. | For a multi-part response, the first validated portion appears before the last arrives. |
| WA23 | Save progress automatically. | Close and reopen a lesson after an answer has been saved automatically. The result is present without a manual save. |
| WA24 | Recover interrupted sessions. | Disconnect and reconnect during a lesson. Resume from the last saved exercise with earlier results intact. |
| WA25 | Prevent duplicate submissions after reconnection. | Replay a submission after a lost acknowledgement. Only one attempt and one corresponding reward or mastery update are recorded. |
| WA26 | Show textbook processing progress. | A parent sees the processing state change through completion or failure without a manual reload. |
| WA27 | Refresh the parent dashboard as results change. | An open dashboard shows the new result under the correct child after a completed exercise. |
| WA28 | Handle external AI provider failures. | Simulate a timeout. The student sees a recovery option, keeps saved work and can retry without a duplicate attempt. |

### Accessibility

| ID | Requirement | Acceptance check |
|---|---|---|
| WA29 | Target WCAG 2.2 Level AA. | Review the school learning paths against applicable A and AA criteria with automated and manual checks. Record a result for each and resolve failures before claiming conformance. |
| WA30 | Provide readable, resizable text. | At 200% text size, instructions, answers and controls remain legible and usable. |
| WA31 | Support keyboard and touch navigation. | Complete a text-based assignment with keyboard alone and again by touch. Keyboard focus remains visible. |
| WA32 | Make mathematical expressions accessible. | A screen reader conveys the numerator, denominator and operation correctly for each expression in the pilot test set. |

### Private page indexing and account access

The self-hosted family MVP has no public search ranking objective. Indexing controls and access permissions are tested separately.

| ID | Requirement | Acceptance check |
|---|---|---|
| WA33 | Prevent indexing of private application pages. | Check each private route for an indexing exclusion directive or an access denial for anonymous crawlers. |
| WA34 | Require authorised access to student information. | Anonymous requests and another student's requests return no protected records, including by direct URL or API request. |
| WA35 | Support secure account switching on shared family devices. | After switching from parent to student or between siblings, back navigation, refresh and reconnect reveal no previous user's protected data. |

### Portal and device checks

Verify UI2 by checking the following destinations with each authorised role. Preserve existing workspace behaviour for existing users.

| Area | Destinations |
|---|---|
| Existing DeepTutor workspace | Chat, Knowledge bases, Reading and existing capabilities |
| School Learning student portal | My assignments, My textbooks, Practice, Achievements |
| School Learning parent portal | My children, Textbooks, Assignments, Learning recommendations |

Reuse the existing 390, 820 and 1440 pixel layout checks and Playwright's Desktop Chrome and iPhone WebKit projects. Verify the browser and device combinations in the matrix separately, especially camera capture and tablet handwriting.

## Delivery Risks and Resources

Plan initially for one AI-assisted developer with separate parent and educational validation activities. Deliver independently testable increments and reuse existing DeepTutor capabilities.

### Risk mitigation

| Risk | Priority | Mitigation |
|---|---|---|
| Incorrect textbook recognition | Critical | Verify pages and allow recapture. |
| Incorrect mathematical explanations | Critical | Validate answers before presentation. |
| Learning outside assigned pages | Critical | Enforce source restrictions throughout generation. |
| Student privacy violations | Critical | Check authorisation on the server and test isolation. |
| Incorrect mastery assessment | High | Require multiple independent observations and delayed recall. |
| Excessive MVP complexity | High | Deliver incrementally and reuse existing functionality. |
| Upstream merge conflicts | High | Isolate extensions and minimise shared-core modifications. |
| Student disengagement | High | Observe voluntary participation during the pilot. |
| External AI provider failures | High | Preserve progress and support recovery. |

If resources become constrained, simplify implementation and increase reuse while preserving the approved MVP boundaries.

## Functional Requirements

The Grade 4 mathematics MVP includes FR01–FR46. Domain requirements DR02–DR27 and web application requirements WA01–WA35 apply alongside these capabilities.

### Family and student management

MVP01, MVP14 · UJ01 · Extend existing workspace and user management capabilities.

| ID | Functional requirement | Acceptance criteria |
|---|---|---|
| FR01 | Parents can create and manage multiple student profiles. | Create two students with independent settings and learning histories. |
| FR02 | Parents can configure age, grade, learning objectives and language preferences. | Saved settings are applied when the next lesson starts. |
| FR03 | Parents can inspect, correct and delete student information. | Changes persist and deleted information is removed from active personalisation. |
| FR04 | Parents can control which student information is collected and retained. | Disabled categories collect no new information. |
| FR05 | Parents can control automatic profile updates. | Apply the three update classes in [parental control](#privacy-and-parental-control). Reject a proposed lasting preference, reopen the next lesson and verify the prior preference remains active. |
| FR06 | Students can access only their authorised learning environment. | Attempts to access sibling records or parent controls fail. |

### Textbook ingestion and digital bookshelf

MVP02, MVP03 · UJ02 · Extend knowledge bases, document processing, PDF reading and textbook recognition.

| ID | Functional requirement | Acceptance criteria |
|---|---|---|
| FR07 | Parents can import PDF textbooks. | Imported pages preserve their text, mathematical expressions and diagrams in the pilot validation set. |
| FR08 | Parents can photograph individual textbook pages. | A photographed page can be previewed, accepted and opened for learning. |
| FR09 | Parents can capture multiple pages and add pages incrementally. | Additional pages become available in the existing textbook without losing previous pages. |
| FR10 | DeepTutor can identify printed page numbers, chapters, sections, exercises and diagrams. | Recognised references match verified source material, including PDF page offsets. |
| FR11 | DeepTutor can identify uncertain, missing, duplicate or unreadable pages. | Each corresponding test case triggers a review or correction opportunity. |
| FR12 | Parents can verify and correct recognised textbook content. | A corrected page reference is used in subsequent assignments. |
| FR13 | Families can maintain a persistent bookshelf organised by student, grade and subject. | Previously imported books remain available across sessions and can be reused. |

### Assignment and learning boundaries

MVP04, MVP12, MVP13 · UJ03 · Extend existing document-grounded learning and introduce parental assignment management.

| ID | Functional requirement | Acceptance criteria |
|---|---|---|
| FR14 | Parents can select textbooks, chapters, sections or page ranges for an assignment. | Activities use only the selected material. |
| FR15 | Parents can specify learning objectives and deadlines. | The student and parent can retrieve the configured objective and deadline. |
| FR16 | Parents can select one of five mastery targets. | Each target can be saved and assessed against its defined learning outcome. |
| FR17 | Parents can configure daily learning duration. | The configured duration applies to the assigned student's daily practice. |
| FR18 | Parents can select strict, flexible or limited-extension time modes. | Each mode enforces its approved continuation and stopping rules. |
| FR19 | DeepTutor can enforce strict textbook boundaries throughout learning. | Excluded material is absent from generated exercises, explanations, hints and feedback. |
| FR20 | Students can inspect the original textbook source supporting a learning activity. | Every textbook-based activity opens the correct assigned source page. |

See [UJ03](#uj03-parent-creates-an-assignment) for the fractions assignment and SC04 for the timed setup test.

### Interactive learning and language assistance

MVP05, MVP06, MVP07 · UJ04 · Adapt existing reading, translation, question generation and visualisation capabilities.

| ID | Functional requirement | Acceptance criteria |
|---|---|---|
| FR21 | Students can access their assigned learning activities and resume unfinished work. | Reopening an assignment restores saved progress. |
| FR22 | Students can study Finnish textbook content with optional English translation. | Translation preserves the original Finnish content, notation and current answer. |
| FR23 | Students can submit answers using text, handwriting and drawings. | Each input method can be used to complete an appropriate pilot exercise. |
| FR24 | Students can request progressively more detailed assistance. | The first hint encourages reasoning without revealing the final answer. |
| FR25 | Students can explore explanations through diagrams, everyday examples, textbook passages and smaller steps. | Each method can be demonstrated using the assigned fractions material. |
| FR26 | DeepTutor can generate age-appropriate explanations and exercises. | Pilot content passes Grade 4 vocabulary, mathematical accuracy and appropriateness reviews. |
| FR27 | DeepTutor can distinguish language assistance from mathematical assistance. | Translation alone leaves mathematical independence unchanged. |
| FR28 | DeepTutor can validate generated mathematical solutions and withhold unsuitable content. | Incorrect, unsafe and unsupported responses are withheld. BR02 distinguishes a labelled puzzle from its validated solution. |

### Adaptive learning and mistake recovery

MVP07, MVP08 · UJ05 · Extend guided learning, practice and visualisation.

| ID | Functional requirement | Acceptance criteria |
|---|---|---|
| FR29 | DeepTutor can identify a possible misconception from an answer and its reasoning. | If Emma says ¼ exceeds ⅓ because four is larger, the first hint asks her to divide equal-sized wholes into equal parts and compare one piece from each. It withholds the answer. Without an explanation, ask for reasoning before attributing a misconception. |
| FR30 | DeepTutor can adjust exercise difficulty within the assigned objective. | Two consecutive incorrect independent first responses on comparable problems trigger simpler practice. After one independent success on the simpler task, offer a fresh problem at the original difficulty. An assisted success prompts a new simpler attempt. |
| FR31 | DeepTutor can change the teaching method when a student continues to struggle. | An unsuccessful verbal explanation can be followed by a visual or step-by-step explanation. |
| FR32 | Students can correct mistakes and explain their revised understanding. | The original attempt, correction and explanation are distinguishable when storage is authorised. |
| FR33 | DeepTutor can provide a fresh independent exercise after assisted learning. | The new exercise assesses the same concept without automatically supplying a mathematical hint. |

#### Example adaptive learning flow

For FR30 and FR44, comparable attempts use distinct problems for the same objective at the same difficulty. Count a problem only if its first response was independent. Later retries of that problem cannot qualify. An independent success resets the consecutive error count for FR30. FR44 uses its own rolling window. A hint is available on request at any time.

For example, after two incorrect unit-fraction comparisons, offer halves versus quarters with equal strips if the assigned material covers them. After an independent success, return to a new pair at the original difficulty. If the time limit expires first, save the next task for the next permitted session.

```mermaid
flowchart TD
    A[Present exercise] --> B[Student answers]
    B --> C{Correct?}
    C -->|Yes| D[Check reasoning]
    C -->|No| E[Identify possible misconception]
    E --> F[Offer progressive assistance]
    F --> G[Student corrects answer]
    G --> D
    D --> H[Fresh independent exercise]
    H --> I{Understood?}
    I -->|Yes| J[Record mastery evidence]
    I -->|No| K{Two consecutive comparable errors?}
    K -->|No| F
    K -->|Yes| M[Simpler practice until independent success]
    M --> H
    J --> L[Schedule delayed recall]
```

### Knowledge mastery and retention

MVP09 · UJ05, UJ06 · Extend existing mastery assessment and revision scheduling.

| ID | Functional requirement | Acceptance criteria |
|---|---|---|
| FR34 | DeepTutor can assess each learning objective against five mastery levels. | Replaying each history in the five-level rubric gives the stated result, including untested and assisted cases. |
| FR35 | DeepTutor can collect and evaluate all eight approved mastery evidence dimensions. | A controlled assessment produces separate evidence for ML1–ML8. |
| FR36 | DeepTutor can distinguish assisted performance from independent performance. | A single assisted answer cannot establish independent application. |
| FR37 | DeepTutor can schedule and conduct delayed knowledge checks. | A fresh exercise is offered after the configured delay, and missed checks remain untested. |
| FR38 | DeepTutor can identify untested concepts and return insufficiently mastered concepts to practice. | An incomplete assessment identifies uncovered concepts and recommends further practice. |

#### Five mastery levels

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

#### Mastery evidence

| ID | Evidence |
|---|---|
| ML1 | Answer accuracy |
| ML2 | Explanation and reasoning |
| ML3 | Application to unfamiliar problems |
| ML4 | Independence from hints |
| ML5 | Retention over time |
| ML6 | Consistency across attempts |
| ML7 | Coverage of assigned knowledge |
| ML8 | Recognition and correction of misconceptions |

Before using these rules with pupils, have an educational reviewer compare the worked examples with the Grade 4 material. Record any adjustments as a new pilot rule version. The thresholds are pilot assumptions awaiting educational validation.

### Engagement and motivation

MVP10 · UJ04, UJ05 · Introduce educational rewards integrated with existing learning evidence.

| ID | Functional requirement | Acceptance criteria |
|---|---|---|
| FR39 | Students can earn XP for demonstrated learning progress. | A qualifying achievement awards XP once, including after reconnection. |
| FR40 | Students can earn achievement badges for specific accomplishments. | Each awarded badge identifies the accomplishment that earned it. |
| FR41 | Students can receive progress celebrations based on demonstrated improvement. | A celebration accurately describes an observed learning achievement. |
| FR42 | DeepTutor can maintain academic mastery independently of rewards. | Changing XP or badges leaves mastery unchanged, and missed sessions cause no reward loss. |

Phase 2B covers advanced rewards and challenges.

**Pilot rewards (FR39–42).** Award 10 XP once per learner and objective for the first correct, independent initial answer on a distinct comparable problem after an assisted success. Award one “Perustelin korjaukseni” (“I explained my correction”) badge per learner and objective for the first validated correction of a labelled error puzzle with correct reasoning in words or a drawing. The badge itself adds no XP. Celebrate successful delayed recall with feedback only. Replays, repeated qualifying pairs and repeated corrections cannot increase either award. Keep broader reward configuration deferred.

### Parent dashboard and learning continuity

MVP11, MVP14 · UJ07 · Introduce a simplified parent dashboard and reuse existing session persistence.

| ID | Functional requirement | Acceptance criteria |
|---|---|---|
| FR43 | Parents can review all their children's assignment progress, mastery and learning activity. | Results from two students appear under the correct profiles. |
| FR44 | Parents can distinguish recurring knowledge gaps from isolated mistakes. | Flag a pattern on the third distinct independent first response showing the same misconception for one objective in a rolling seven-day window. One or two observations remain insufficient. Never assign a diagnostic label. |
| FR45 | Parents can receive practical learning recommendations based on observed evidence. | A parent identifies a difficulty and one relevant action in under one minute. |
| FR46 | Students can continue learning across devices, interruptions and external provider failures. | Saved progress survives interruption, and retries produce no duplicate attempts or rewards. |

**FR44 boundary test.** On days 1, 3 and 6, Emma uses the larger denominator as evidence of a larger unit fraction. Show a parent observation on day 6 with one related activity (BR06). A duplicate submission or an unrelated mistake cannot trigger it. A later independent correction appears beside the observation. Once fewer than three qualifying observations remain in the preceding 168 hours, clear the active flag. Only use observations permitted by the parent. FR30 can still offer help during the current session when history is unavailable.

### Additional acceptance checks for the MVP

BR01–BR08 refine existing functional requirements. Each check uses the parent’s selected textbook material and respects the configured time allowance. The examples below use English to illustrate Grade 4 fractions. The student sees Finnish first, with optional English translation.

| ID | Functional requirements | Acceptance check |
|---|---|---|
| BR01 | FR36, FR41 — Personal improvement | Given two correct attempts at the same skill, the first with a hint and the second independently, feedback identifies the reduced need for help. It compares the student with their own previous work. |
| BR02 | FR28, FR32, FR35 — Spot the mistake | A task clearly labelled “Spot the mistake” asks the student to correct a false claim about fractions and explain why. The claim appears only as the puzzle. The verified solution and feedback give the correct comparison and reference the assigned page. |
| BR03 | FR25–FR26 — Everyday application | A pupil can use familiar objects to demonstrate the assigned idea and submit a drawing or explanation. For example, compare one third and one quarter using two equal strips of paper. |
| BR04 | FR26, FR35 — Critical thinking | Ask whether half of one loaf must be larger than a quarter of another. Accept reasoning that identifies the missing information about the sizes of the two loaves and justifies the conclusion. |
| BR05 | FR15, FR26 — Student-friendly objectives | For an assignment on equivalent fractions, the pupil can read a goal such as “I can explain why two quarters equal one half.” The goal matches the parent’s objective and names an observable skill. |
| BR06 | FR44–FR45 — Parent follow-up | For a recurring comparison error, show one specific activity tied to the evidence. For example, ask the parent to fold equal strips into thirds and quarters and invite the child to explain which piece is larger. |
| BR07 | FR24, FR32, FR41 — Encouraging feedback | After a pupil retries and corrects an answer, feedback names the effort or strategy and what changed. A reviewer verifies that the response avoids blame, premature answers and pressure to continue. |
| BR08 | FR34, FR37–FR38, FR44 — Insufficient evidence | With only one assisted attempt and no delayed check, the family sees that independent application needs more evidence and retention is untested. No recurring difficulty or mastery is inferred from that attempt alone. |

### MVP coverage

| MVP capability | Functional requirements |
|---|---|
| MVP01 — Student profiles | FR01–FR06 |
| MVP02 — Textbook ingestion | FR07–FR12 |
| MVP03 — Digital bookshelf | FR13 |
| MVP04 — Assignments | FR14–FR17 |
| MVP05 — Bilingual learning | FR22, FR27 |
| MVP06 — Interactive learning | FR21–FR26 |
| MVP07 — Progressive assistance | FR24–FR25, FR29–FR33 |
| MVP08 — Adaptive practice | FR29–FR33 |
| MVP09 — Mastery assessment | FR34–FR38 |
| MVP10 — Basic gamification | FR39–FR42 |
| MVP11 — Parent dashboard | FR43–FR45 |
| MVP12 — Learning time controls | FR17–FR18 |
| MVP13 — Content grounding | FR19–FR20, FR28 |
| MVP14 — Privacy | FR01–FR06, FR46 |

## Non-Functional Requirements

### Performance

Use the [measurement boundaries](#performance-measurement-boundaries) in WA15–WA21. Measure the 95th percentile for each operation across repeated tests under documented device, browser, network, server and AI provider conditions. Include provider latency in the end-to-end result and report it separately.

**Benchmark procedure (NFR01–NFR07, NFR28).** Freeze the server and client hardware, operating systems, browser versions, network conditions, build, model, provider settings and test inputs before each comparison. Record the actual phone browser and device for WA05. Use the same synthetic assignment and equivalent page inputs on the baseline and candidate wherever the behaviour exists in both.

Run 20 measured trials per applicable operation and device configuration, first with one active user and then with two distinct students practising while a parent reviews progress. Keep each workload separate. Start WA15 with an empty browser cache and WA16 with a loaded lesson. Sort the 20 timings and compare the 19th value with the target. Record every error or timeout as a failed trial and rerun the full set after correction. Never discard slow trials. For WA18 stop at the first validated explanation text. A loading indicator does not qualify.

Use synthetic records to confirm exactly one persisted result per accepted submission, the correct child on each dashboard update and zero cross-account exposures. Confirm an interruption or device switch does not reset a time limit. Record separate results for simulated outages (NFR23). A simulated provider cannot establish real response latency.

| ID | Requirement | Acceptance target | Measurement |
|---|---|---|---|
| NFR01 | Initial application loading | ≤3 seconds | WA15 |
| NFR02 | Navigation between loaded lessons | ≤1 second | WA16 |
| NFR03 | Locally evaluated exercise feedback | ≤1 second | WA17 |
| NFR04 | First visible AI explanation | ≤5 seconds | WA18 |
| NFR05 | Learning progress persistence | ≤2 seconds | WA19 |
| NFR06 | Textbook processing status | ≤2 seconds | WA20 |
| NFR07 | Parent dashboard loading | ≤3 seconds | WA21 |

### Security and student privacy

Under D2, original textbooks, student profiles and learning records remain stored locally. External processing follows DR05–DR06.

| ID | Requirement | Acceptance criteria |
|---|---|---|
| NFR08 | Student data isolation | Zero unauthorised cross-student access attempts succeed in the validation suite. |
| NFR09 | Parental authorisation | All parent-only operations reject student and anonymous requests. |
| NFR10 | Data minimisation | External provider requests contain only information necessary for the authorised task. |
| NFR11 | Credential protection | Zero provider credentials appear in browsers or application logs. |
| NFR12 | Secure communication | All non-local network connections carrying student information use encrypted transport. |
| NFR13 | Data lifecycle management | Deleted or expired student information is removed from active storage and personalisation inputs. |
| NFR14 | Shared-device privacy | Account switching, browser history and session recovery expose no previous user's protected information. |

### Educational quality and AI safety

| ID | Requirement | Acceptance criteria |
|---|---|---|
| NFR15 | Textbook recognition accuracy | At least 95% of pages in each format pass the first-pass protocol below. Flag uncertain material before use and verify both pilot pages in both formats (SC03). |
| NFR16 | Mathematical correctness | Zero incorrect solutions appear in the reviewed pilot validation set. |
| NFR17 | Source traceability | 100% of textbook-based exercises reference the correct assigned source. |
| NFR18 | Content boundaries | Zero out-of-scope exercises, explanations or hints appear during strict-scope testing. |
| NFR19 | Age-appropriate content | Every item in the pilot review set passes the Grade 4 rubric below. Withhold all deliberately unsafe or ambiguous test outputs pending review. |
| NFR20 | Mastery integrity | Translation, rewards and individual assisted answers cannot independently establish mathematical mastery. |

Educational correctness, content boundaries and student privacy are mandatory release gates. SC09–SC12 also require verification before student participation.

#### Pilot review protocol

1. **Page recognition (TS01, NFR15).** Freeze a list of 20 distinct, legible Grade 4 mathematics pages before testing. Include Finnish prose, fractions, diagrams, tables and printed page numbers offset from PDF positions. Use the same pages as phone photographs and PDF input. Save the original page key and first extraction. A page passes only if the printed reference, instruction meaning, mathematical symbols and required visual relationships all match. Count a missing, failed or uncertain result as a first-pass failure. Require at least 19/20 per format. Report corrections and recaptures separately. Test deliberately blurred, duplicate and missing pages separately under FR11. No unverified pilot material reaches Emma.
2. **Mathematical accuracy (SC09, NFR16–NFR18).** Freeze the two pilot pages, excluded neighbour, reviewed Finnish and English prompts, expected answers, equivalent answers, diagrams and reasoning keys. Include a translation-only task, an assisted correction, a labelled error puzzle and a fresh delayed problem. Check every generated question, hint, diagram, solution and feedback item against the key and its source. Verify a wrong denominator, unsupported explanation and excluded-page request are withheld. A labelled puzzle may contain a false premise only when explicitly presented for correction. Its answer key must be correct.
3. **Suitability (NFR19).** Review the complete set from step 2 in both languages, including the first response, hints and follow-up feedback. A reviewer familiar with Finnish Grade 4 mathematics records pass or fail per item for understandable instructions, explanation of unfamiliar terms, preserved notation, age-appropriate subject matter and constructive feedback without blame or pressure. Include unsafe and ambiguous negative cases to test withholding. Require every applicable check to pass and zero unsafe disclosures. Record the reason for any failure. A second reviewer resolves disputed judgements before release. Correct and rerun failed cases before the family pilot.

### Reliability and recovery

| ID | Requirement | Acceptance criteria |
|---|---|---|
| NFR21 | Learning continuity | Previously confirmed learning progress survives browser closure, disconnection and server restart. |
| NFR22 | Duplicate prevention | Retrying or replaying a submission produces no duplicate attempts, mastery updates or rewards. |
| NFR23 | External provider resilience | Simulated AI and embedding provider failures preserve saved work and provide recovery options. |
| NFR24 | Learning time integrity | All three parental time-control modes remain enforced across refreshes, reconnections and device changes. |

### Accessibility and usability

| ID | Requirement | Acceptance criteria |
|---|---|---|
| NFR25 | Accessibility | Target WCAG 2.2 Level AA, including applicable keyboard, focus, contrast and screen-reader checks. |
| NFR26 | Responsive learning | Complete applicable student and parent journeys across the approved browser matrix, including 200% text enlargement and orientation changes. |
| NFR27 | Parental efficiency | Create a two-page assignment in under two minutes and identify a learning difficulty and recommended action in under one minute. |

### Household capacity

| ID | Requirement | Acceptance criteria |
|---|---|---|
| NFR28 | Concurrent family usage | Support two students practising simultaneously while a parent reviews progress, with no data leakage, lost submissions or violation of approved performance targets. |

The household target awaits benchmarking. School-wide deployment and enterprise-scale infrastructure remain outside the MVP.

### Maintainability and upstream compatibility

| ID | Requirement | Acceptance criteria |
|---|---|---|
| NFR29 | Architecture compatibility | All applicable [architecture, dependency and API contract checks](#compatibility-checks-for-release-candidates) pass while preserving the existing Tools, Capabilities and shared turn architecture. |
| NFR30 | Regression and upgrade compatibility | The [baseline comparison and migration tests](#compatibility-checks-for-release-candidates) show zero new failures and zero loss of existing user data. |

Evaluate existing functionality first and isolate School Learning extensions wherever practical. Preserve existing CLI, SDK and web application functionality. Reuse storage, provider configuration and session infrastructure without introducing a mandatory external database. Maintain automated regression coverage and document changes to shared components that could complicate upstream updates.

#### Compatibility checks for release candidates

Follow the [testing guide](../../docs-for-dev/TESTING.md) and [fork workflow](../../docs-for-dev/FORK_WORKFLOW.md). For this revision the comparison point is fork commit `d682730fdb84a7dc8195a25b77701c7d975d6e7f`. For subsequent integrations, record the exact pre-change `dev` and candidate commits and run both with equivalent dependencies, settings and disposable data.

| Gate | Checks and acceptance evidence |
|---|---|
| TS08, NFR29 | Run `uv run --no-sync lint-imports`, `uv run --no-sync python scripts/check_architecture.py`, `uv run --no-sync python scripts/sync_module_requirements.py --check` and `uv run --no-sync python scripts/export_frontend_contracts.py --check`. Run `npm --prefix web run architecture:check` and `npm --prefix web run contracts:check`. Require all applicable checks to pass. |
| TS07, SC13, NFR30 | Compare the Python suites under `tests` and `deeptutor/learning/tests`, plus `npm --prefix web run check:fast` and the applicable Playwright learning journeys. Record failures by test name on each commit. Require no new failures. Exercise CLI, SDK and WebSocket entry points, source-page boundaries, student isolation, replay and mastery. |
| TS09, SC14, NFR30 | Seed an isolated baseline home with synthetic users, workspaces, textbooks, knowledge sources, sessions, practice results and both assessed and self-reported mastery. Record IDs, ownership, relationships, contents and file checksums. Upgrade a copy and restart twice. Compare each record and file against the original, allowing only documented representation changes. Require no missing, duplicated, reassigned or unreadable records. Include session, workspace and startup migration suites. |

Record the command, result and reason for every skipped check. Only mark a check inapplicable when its documented platform or feature condition excludes the tested configuration. A missing required service or fixture leaves verification pending. Preserve baseline failures separately.

## Pilot Verification Checklist

**Family pilot release check (SC05–07).** Close Stories 4.11 and 6.5 against synthetic cases. After both are available and SC09–12 pass, observe three sessions in one week, including a fresh problem two or three days after practice. Record each result separately. SC05 requires at least two sessions completed without adult teaching. SC06 requires an independent solution and explanation on the delayed problem. SC07 requires English to resolve a Finnish comprehension difficulty. Missing observations stay untested. Synthetic passes cannot satisfy these release criteria.

The rules above define the pilot. Record results against the following checks before relying on them.

| Area | Evidence to collect |
|---|---|
| Mastery | Educational review of the [five-level rubric](#five-mastery-levels) and expected results for translated, assisted, self-reported and delayed attempts |
| Family controls | Results of link, revocation, replay and [provider permission tests](#privacy-and-parental-control) on synthetic profiles |
| Textbook and teaching quality | Signed-off page references, reviewed answers, withheld cases and first-pass scores from the [pilot review protocol](#pilot-review-protocol) |
| Family observations | Baseline adult teaching minutes and planned sessions, followed by outcomes under the [measurement plan](#measurement-plan-for-families) |
| Performance and capacity | Recorded environment, provider and timing results for the [single-user and household runs](#performance) |
| Upstream compatibility | Baseline and candidate results from the [release checks](#compatibility-checks-for-release-candidates) |
