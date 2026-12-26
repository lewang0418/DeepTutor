---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8]
lastStep: 8
status: 'complete'
completedAt: '2026-12-26T12:43:22+02:00'
inputDocuments:
  - '_bmad-output/planning-artifacts/prd.md'
  - '_bmad-output/planning-artifacts/product-brief-DeepTutor-2026-12-25.md'
  - '_bmad-output/planning-artifacts/ux-design-specification.md'
  - '_bmad-output/planning-artifacts/validation-report-2026-12-25-revised.md'
  - '_bmad-output/planning-artifacts/ux-design-directions.html'
  - '_bmad-output/planning-artifacts/ux-color-themes.html'
  - '_bmad-output/project-context.md'
  - '_bmad-output/brainstorming/brainstorming-session-2026-12-25-1439.md'
  - 'docs-for-dev/ARCHITECTURE.md'
  - 'docs-for-dev/RUNTIME_DESIGN.md'
  - 'docs-for-dev/DATA_STORAGE.md'
  - 'docs-for-dev/MODULES.md'
  - 'docs-for-dev/PLUGINS.md'
  - 'docs-for-dev/workspaces.md'
  - 'docs-for-dev/PRACTICE.md'
  - 'docs-for-dev/READING_EXTENSIONS.md'
  - 'docs-for-dev/SECURITY_GUARD.md'
  - 'docs-for-dev/I18N.md'
  - 'docs-for-dev/TESTING.md'
  - 'docs-for-dev/FORK_WORKFLOW.md'
  - 'docs-for-dev/EVENTS_AND_PROGRESS.md'
  - 'docs-for-dev/TOOLS_AND_CAPABILITIES.md'
  - 'docs-for-dev/SOURCE_VISUALS.md'
  - 'docs/pages/en/docs/learning-workspace/index.md'
workflowType: 'architecture'
project_name: 'DeepTutor'
user_name: 'Leon'
date: '2026-12-26T11:27:38+02:00'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._


## Project Context Analysis

### Requirements Overview

The [PRD](prd.md) defines 46 functional and 30 non-functional requirements. The [UX specification](ux-design-specification.md) covers seven MVP journeys, 26 proposed component responsibilities and 54 consistency patterns. The project context supplies 48 implementation rules.

| Domain | Requirements | Architectural responsibility |
|---|---|---|
| Student profiles and parental controls | FR01–06 | Identity, permissions and privacy |
| Textbook ingestion | FR07–13 | Recognition, verification and storage |
| Assignment management | FR14–20 | Scope, objectives and time policies |
| Interactive learning | FR21–28 | Exercises, translation and assistance |
| Adaptive learning | FR29–33 | Misconception detection and recovery |
| Academic mastery | FR34–38 | Evidence and retention |
| Engagement | FR39–42 | XP and achievements |
| Parent reporting | FR43–45 | Progress and recommendations |
| Learning continuity | FR46 | Persistence and recovery |

The browser MVP focuses on Finnish Grade 4 mathematics, photographed and PDF textbooks, strict assignments, five academic mastery levels, basic XP and achievements. Preserve the PRD’s deferred features, including advanced personalisation, gamification and examination preparation. AI companions remain permanently excluded.

**Non-functional requirements.** NFR01–07 set the following 95th-percentile limits under the PRD benchmark procedure. NFR28 requires two students practising concurrently while a parent reviews progress.

| Operation | Limit |
|---|---|
| Initial application loading | 3 seconds |
| Lesson navigation | 1 second |
| Locally evaluated feedback | 1 second |
| First visible AI explanation | 5 seconds |
| Progress persistence | 2 seconds |
| Textbook processing status | 2 seconds |
| Parent dashboard loading | 3 seconds |

NFR08–14 cover access and data protection. NFR15–20 govern recognition, correctness, source scope, age suitability and mastery integrity. NFR21–24 cover continuity, duplicate prevention, provider recovery and time controls. NFR25–27 require WCAG 2.2 AA as the accessibility target, responsive journeys and efficient parent workflows. NFR29–30 protect architecture contracts, upgrades and existing data.

**Scale and complexity.** This is a high-complexity full-stack web extension. Approximately 10–12 logical areas share responsibilities within DeepTutor. That estimate implies no particular deployment topology. Interactive handwriting, responsive layouts, learning policies, linked identities, evidence, AI validation and upstream compatibility account for most of the complexity. Existing streaming, replay and self-hosted infrastructure reduce the communication and infrastructure work.

### Technical Constraints & Dependencies

Follow an extension-first approach. The browser workspace reaches FastAPI and WebSocket adapters. Tutoring turns pass through TurnApplicationService, TurnEngine and ChatOrchestrator to registered Tools and Capabilities using shared services, storage and providers.

| Candidate | Preliminary treatment |
|---|---|
| Next.js workspace, Classic and Modern layouts, FastAPI, durable turns, WebSocket streaming and replay, model provider management | Reuse existing foundations. |
| Practice scheduler, knowledge bases, document processing, PDF and immersive reading, question generation, visualisation, guided learning, mastery, authentication and localisation | Extend where the pilot exposes gaps. |
| Parent-child relationships, assignment scope enforcement, school mastery evidence, learning time policies and parent dashboard | Introduce isolated responsibilities. |

Verify reuse against pilot scenarios. This analysis selects no new framework, database, infrastructure or deployment topology.

| ID | Constraint | Implication |
|---|---|---|
| AC01 | Upstream compatibility | Preserve modules, Tools, Capabilities and shared turn execution. Minimise shared-core changes. |
| AC02 | Household authorisation | Verify identity, role, applicable student link and assignment permissions. Workspace membership alone grants no parental authority. |
| AC03 | Strict textbook boundaries | Enforce current verified scope across retrieval, generation, translation, hints, visuals, feedback and source inspection. Recheck after changes, restoration and replay. |
| AC04 | Academic mastery integrity | Distinguish independent work, mathematical help, translation, corrections and delayed recall. Extend existing mastery evidence and keep XP and achievements separate. |
| AC05 | Learning continuity | Preserve confirmed progress across browser closure, device changes, disconnection and server restart. Retries must never duplicate attempts, mastery updates or rewards. |
| AC06 | AI content quality | Validate mathematical correctness, age suitability and source consistency before presentation. |
| AC07 | Privacy and data lifecycle | Control collection, parental correction, deletion, retention and minimum necessary provider disclosure. |

### Cross-Cutting Concerns Identified

| ID | Concern |
|---|---|
| XC01 | Authentication and authorisation |
| XC02 | Student data isolation |
| XC03 | Assignment scope enforcement |
| XC04 | Source traceability |
| XC05 | Mathematical correctness |
| XC06 | Mastery evidence integrity |
| XC07 | Idempotency and recovery |
| XC08 | Privacy and retention |
| XC09 | Provider failure handling |
| XC10 | Learning time enforcement |
| XC11 | Finnish and English localisation |
| XC12 | Accessibility and responsive behaviour |
| XC13 | Upstream compatibility |
| XC14 | Data migration and regression protection |

## Starter Template Evaluation

### Primary Technology Domain

The Grade 4 mathematics MVP extends DeepTutor’s full-stack browser application. The reviewed checkout is DeepTutor 1.7.7. The local environment uses Python 3.11.14, FastAPI 0.168.4, Pydantic 2.14.4 and Node.js 22.22.2. The web lockfile resolves Next.js 16.4.5, React 19.2.3, TypeScript 5.9.3 and Tailwind CSS 3.4.19. These versions describe the baseline at review.

### Starter Options Considered

| Option | Fit and trade-off |
|---|---|
| Existing DeepTutor application | Preserves the workspace, shared runtime, providers, test infrastructure and deployment workflows. |
| [New Next.js application](https://nextjs.org/docs/app/api-reference/cli/create-next-app) | Duplicates existing TypeScript, Tailwind and ESLint foundations and requires workspace integration. |
| [Full Stack FastAPI Template](https://github.com/fastapi/full-stack-fastapi-template) | Introduces PostgreSQL, SQLModel, Vite and additional UI conventions that increase upstream maintenance. |
| Separate School Learning application | Splits the user experience and duplicates integration work. |

### Selected Starter — Existing DeepTutor Application

Extend the Next.js workspace with School Learning views, FastAPI with school endpoints, the shared turn runtime with learning capability extensions and existing services with educational domain behaviour. These are conceptual responsibilities pending detailed boundaries. Retain existing optional Redis coordination, WebSocket streaming and replay. Evaluate SQLite and migration strategy in Step 4.

No scaffolding command is required. The first implementation story should establish extension boundaries and verify the existing application baseline before adding School Learning behaviour.

| ID | Foundation decision |
|---|---|
| FD01 | Retain the existing repository structure. |
| FD02 | Retain Python and FastAPI for backend development. |
| FD03 | Retain Next.js, React and TypeScript for frontend development. |
| FD04 | Retain Tailwind and existing workspace design tokens. |
| FD05 | Preserve Classic and Modern layouts. |
| FD06 | Reuse existing authentication infrastructure where suitable. |
| FD07 | Preserve the durable turn execution architecture. |
| FD08 | Extend existing Tools and Capabilities where appropriate. |
| FD09 | Reuse existing storage abstractions where suitable. |
| FD10 | Preserve existing model provider integrations. |
| FD11 | Use project-local Python environments through uv. |
| FD12 | Retain npm and the existing frontend lockfile. |
| FD13 | Reuse existing testing and quality tooling. |
| FD14 | Preserve existing deployment compatibility. |
| FD15 | Avoid unnecessary dependencies and framework upgrades. |
| FD16 | Isolate fork-specific educational extensions. |

Use pytest, Ruff, mypy and Import Linter for Python and dependency boundaries. Retain ESLint, TypeScript, the Node test runner, Vitest and Playwright for the web application. Preserve Docker and source workflows.

## Core Architectural Decisions

### Data Architecture

**Scope and rationale.** Use a dedicated local School Learning SQLite database for the self-hosted family pilot. The reviewed environment has SQLite 3.50.4 and aiosqlite 0.22.1. SQLite keeps deployment simple and allows one writer at a time. Verify concurrent use by two learners and a parent, recovery and [WAL compatibility](https://sqlite.org/wal.html) before release. Reconsider PostgreSQL if measured contention or deployment requirements justify the additional operations.

**Refinement of Step 2.** Existing guardian relationships and learner profiles cover part of the parent-child requirement. Reuse multi_user/guardians.py, learner_profile.py, learning_access.py, guardian_reading.py and audit.py where the pilot permits. Preserve the existing users, workspaces, knowledge bases, sessions and practice scheduler. Guardian grants already include assign_materials, manage_restrictions, view_reports and reset_credentials. Verify their fit per school operation.

**Ownership.** Keep existing identity, guardian, profile, chat, workspace and practice records in their current stores. Use the existing path and account infrastructure to locate school_learning.sqlite3 and protected textbook and answer assets. Resolve exact paths against the security model. The school database owns academic records. Keep upstream references as stable IDs, check them at use and reconcile cross-store failures explicitly. Local transactions cannot guarantee atomic writes across independent stores. Isolating migrations reduces upstream conflicts and supports coordinated backup, restore and extension disablement.

#### Storage decisions

| ID | Decision |
|---|---|
| DA01 | Use SQLite for the self-hosted MVP. |
| DA02 | Isolate School Learning tables in a dedicated database. |
| DA03 | Reuse existing identity and guardian records. |
| DA04 | Follow Pydantic conventions for boundary validation. |
| DA05 | Enforce relational constraints and foreign keys. |
| DA06 | Maintain ordered, versioned schema migrations. |
| DA07 | Require coordinated backups before migrations. |
| DA08 | Verify restoration using synthetic upgrade fixtures. |
| DA09 | Keep large textbook and answer assets outside relational tables. |
| DA10 | Store asset references, ownership and integrity metadata in the database. |
| DA11 | Use short transactions and bounded contention handling. |
| DA12 | Keep Redis optional for the pilot. |
| DA13 | Prevent stale caches from bypassing permissions or assignment scope. |
| DA14 | Use domain-specific repository interfaces for storage access. |
| DA15 | Preserve a future PostgreSQL migration path. |
| DA16 | Validate SQLite runtime compatibility before enabling concurrent WAL operation. |

#### Conceptual model

These responsibilities may share storage or extend existing records. The diagram shows core logical relationships across stores.

| ID | Entity | Responsibility |
|---|---|---|
| DM01 | SchoolTextbook | Textbook identity and ownership |
| DM02 | TextbookPage | Printed page and verified content |
| DM03 | TextbookSection | Chapters and sections |
| DM04 | LearningObjective | Knowledge and skills |
| DM05 | Assignment | Parent-configured learning task |
| DM06 | AssignmentScope | Permitted textbook content |
| DM07 | AssignmentObjective | Objectives and mastery targets |
| DM08 | LearningSession | School-specific session state |
| DM09 | Exercise | Validated learning activity |
| DM10 | ExerciseAttempt | Student response and outcome |
| DM11 | AssistanceEvent | Translation, hints and explanations |
| DM12 | MasteryEvidence | Evidence supporting assessment |
| DM13 | ObjectiveMastery | Calculated mastery level |
| DM14 | ReviewSchedule | Delayed knowledge checks |
| DM15 | LearningTimeLedger | Daily learning time consumption |
| DM16 | Achievement | Earned achievements |
| DM17 | RewardEvent | XP and reward history |
| DM18 | LearningObservation | Evidence-backed learning difficulties |
| DM19 | ParentRecommendation | Suggested parental actions |

```mermaid
erDiagram
    USER ||--o{ GUARDIAN_LINK : has
    GUARDIAN_LINK }o--|| LEARNER : authorises
    LEARNER ||--o{ ASSIGNMENT : receives
    TEXTBOOK ||--o{ PAGE : contains
    ASSIGNMENT ||--o{ ASSIGNMENT_SCOPE : defines
    ASSIGNMENT_SCOPE }o--|| PAGE : permits
    ASSIGNMENT ||--o{ ASSIGNMENT_OBJECTIVE : targets
    ASSIGNMENT_OBJECTIVE }o--|| OBJECTIVE : references
    ASSIGNMENT ||--o{ LEARNING_SESSION : contains
    LEARNING_SESSION ||--o{ EXERCISE : presents
    EXERCISE ||--o{ ATTEMPT : receives
    ATTEMPT ||--o{ ASSISTANCE_EVENT : records
    ATTEMPT ||--o{ MASTERY_EVIDENCE : produces
    MASTERY_EVIDENCE }o--|| OBJECTIVE : assesses
    LEARNER ||--o{ OBJECTIVE_MASTERY : demonstrates
    LEARNER ||--o{ REWARD_EVENT : earns
    LEARNER ||--o{ REVIEW_SCHEDULE : follows
```

#### Integrity rules

| ID | Rule |
|---|---|
| DI01 | Every student-specific record has an authorised ownership scope. |
| DI02 | Every textbook-based exercise references verified source material. |
| DI03 | Version assignment scope changes. |
| DI04 | Check current permissions when restoring saved sessions. |
| DI05 | Distinguish original attempts and corrections while retention is authorised. |
| DI06 | Record translation separately from mathematical assistance. |
| DI07 | Calculate mastery from qualifying evidence. |
| DI08 | XP cannot directly increase academic mastery. |
| DI09 | Duplicate submissions cannot create duplicate attempts or rewards. |
| DI10 | Enforce learning time across devices. |
| DI11 | Commit related academic updates atomically. |
| DI12 | Deletion covers derived learning records and personalisation inputs. |

### Authentication & Security

**Decision.** Reuse DeepTutor accounts, existing login and session handling, HTTP require_auth and WebSocket ws_require_auth. The local baseline uses bcrypt 5.1.0 and python-jose 3.5.0. School Learning requires an authenticated identity even when the host permits a synthetic administrator. Preserve unrelated DeepTutor behaviour. Avoid duplicate credentials, defer external identity integration and revisit passwordless student options later.

**Authority.** Combine explicit school parent authority with active guardian relationships and operation-specific permissions. The household administrator manages accounts, grants or revokes parent authority, authorises links to existing children and configures system providers. Administration alone confers no school-record access. An authorised parent can create a child under their account. Access to an existing child requires current parent authority and a valid link. Students complete their own exercises, request hints and review their own permitted evidence and achievements.

Reuse assign_materials, manage_restrictions, view_reports and reset_credentials. Keep additional grants scoped to the relevant guardian relationship in the School Learning extension.

| ID | Permission | Purpose |
|---|---|---|
| GP01 | manage_learning_profile | Edit educational preferences. |
| GP02 | manage_learning_time | Set duration and time policies. |
| GP03 | manage_data_retention | Configure retention and deletion policies. |
| GP04 | manage_external_processing | Authorise external AI processing. |
| GP05 | manage_student_data | Inspect, correct and delete student data. |

**Enforcement.** Authenticate, check current role, ownership or active link, required permission and applicable scope and time policies before executing an operation. Reject failed checks and audit relevant events. Apply the same policy to source files, generated content, jobs and replay. See [OWASP authorisation guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) and [WebSocket guidance](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html).

**External processing.** Disable external recognition, embeddings, exercise generation, evaluation, tutoring explanations and translation for student content until the linked parent enables each purpose. Before activation disclose provider, purpose, data categories, retention terms or unknown status and deletion controls. Check permission again before every dispatch, including retries and queued work. Report provider deletion separately from local deletion.

| ID | Decision |
|---|---|
| AS01 | Require authenticated access to School Learning. |
| AS02 | Reuse existing DeepTutor authentication. |
| AS03 | Preserve the account role and learner preset model. |
| AS04 | Introduce explicit school parent authority. |
| AS05 | Reuse existing guardian relationships. |
| AS06 | Require an authorised relationship for access to an existing child. |
| AS07 | Enforce permissions server-side and deny by default. |
| AS08 | Validate ownership on every protected resource. |
| AS09 | Revalidate permissions during session restoration and replay. |
| AS10 | Enforce assignment boundaries during retrieval and generation. |
| AS11 | Apply equivalent protections to HTTP, WebSocket and background jobs. |
| AS12 | Require encrypted transport for non-local student data. |
| AS13 | Keep provider credentials exclusively server-side. |
| AS14 | Require purpose-specific parental approval for external processing. |
| AS15 | Minimise personal information transmitted to providers. |
| AS16 | Immediately enforce revocation on subsequent operations. |
| AS17 | Clear protected client state when switching accounts. |
| AS18 | Prevent sensitive information appearing in logs. |
| AS19 | Audit parental changes and relevant security events. |
| AS20 | Enforce configurable retention and deletion policies. |
| AS21 | Protect textbook and student answer files from unauthorised access. |
| AS22 | Validate uploaded file types, sizes and content. |
| AS23 | Restrict student access to unrelated tools and capabilities. |
| AS24 | Protect local storage and backups with filesystem permissions and encrypted deployment storage. |
| AS25 | Test cross-student isolation and revoked access automatically. |

#### Security acceptance tests

Deny another learner’s assignment, an unrelated child’s records, student calls to parent-only APIs, revoked guardian access to saved sessions and excluded textbook pages. Restore sessions under current scope even when historical scope was broader. After provider revocation, dispatch zero new student-content requests. Account switching must hide the previous user’s protected content. Disable School Learning when authentication is off. Remove deleted information from active storage and personalisation.

### API & Communication Patterns

Use REST for resource management and authoritative academic submissions. Use the existing durable WebSocket runtime for AI interactions. A second socket, GraphQL layer or independent service would duplicate existing infrastructure. The reviewed FastAPI 0.168.4 and WebSocket protocol 2.0 baseline supports this approach.

#### Proposed REST contracts

Paths are relative to /api/school. Reuse an existing equivalent where access controls and semantics match. Resolve current permissions for every operation, including original page downloads and results retrieved after retries.

| Area | Operations |
|---|---|
| Profiles | GET and POST /students, GET and PATCH /students/{id} |
| Parental controls | GET and PUT /students/{id}/controls, DELETE /students/{id}/learning-data |
| Books | GET and POST /textbooks, POST /textbooks/{id}/imports, GET /imports/{id} |
| Pages | GET /textbooks/{id}/pages, PATCH /pages/{id}, POST /pages/{id}/verify, GET /pages/{id}/source |
| Assignments | POST /assignments, GET and PATCH /assignments/{id}, POST /assignments/{id}/preview, POST /assignments/{id}/publish |
| Assignment lists | GET /students/{id}/assignments, GET /me/today |
| Sessions | POST /assignments/{id}/sessions, GET /sessions/{id}, GET /sessions/{id}/exercise, PUT /sessions/{id}/draft, POST /sessions/{id}/complete |
| Assessment | POST /exercises/{id}/attempts, GET /attempts/{id} |
| Reports | GET /students/{id}/progress, GET /students/{id}/mastery, GET /students/{id}/evidence, GET /students/{id}/recommendations, GET /students/{id}/achievements, GET /family/overview |

#### Turn and replay semantics

A hint request starts an authorised learning turn through /ws. TurnApplicationService resolves current school context via shared domain services. The learning capability generates and validates a scoped hint. Only approved student-facing output may be streamed or replayed. Keep raw reasoning, internal tool calls and unvalidated content out of student views. Use existing subscriptions and after_seq for recovery. The following mappings describe educational uses of existing events.

| ID | Educational meaning | Protocol event |
|---|---|---|
| EV01 | Learning activity started | stage_start |
| EV02 | Explanation being prepared | progress |
| EV03 | Validated explanation available | content |
| EV04 | Hint available | result |
| EV05 | Textbook source available | sources |
| EV06 | Student input required | wait_for_input |
| EV07 | Visual explanation available | result |
| EV08 | Recoverable failure | error |
| EV09 | Activity completed | done |

#### Submission and recovery

Use a stable submission ID scoped to the learner and exercise. Enforce uniqueness during concurrent retries. After a lost acknowledgement, reauthorise and return the original result or pending state for matching content. Reject different content under the same ID. Persist the original submission during asynchronous assessment. Commit final academic outcomes, mastery changes and rewards atomically once. Event replay never awards credit.

| Code | HTTP | Recovery |
|---|---|---|
| AUTH_REQUIRED | 401 | Request sign-in. |
| ACCESS_DENIED | 403 | Block the operation. |
| RESOURCE_NOT_FOUND | 404 | Avoid disclosing inaccessible resources. |
| ASSIGNMENT_SCOPE_CHANGED | 409 | Reload current scope. |
| SUBMISSION_CONFLICT | 409 | Resolve conflicting content. |
| INVALID_PAGE_SELECTION | 422 | Highlight affected pages. |
| LEARNING_TIME_EXHAUSTED | 403 | Apply the time policy. |
| RATE_LIMITED | 429 | Respect the retry interval. |
| PROVIDER_UNAVAILABLE | 503 | Preserve progress and offer recovery. |

Use existing error envelopes for WebSocket failures.

#### API decisions

| ID | Decision |
|---|---|
| API01 | Reuse FastAPI for School Learning APIs. |
| API02 | Introduce the /api/school namespace. |
| API03 | Preserve the existing /ws endpoint. |
| API04 | Preserve WebSocket protocol 2.0 compatibility. |
| API05 | Use REST for resource management and academic submissions. |
| API06 | Use existing durable turns for AI learning interactions. |
| API07 | Use Pydantic request and response contracts. |
| API08 | Generate API documentation through existing OpenAPI infrastructure. |
| API09 | Register APIs through existing module conventions. |
| API10 | Enforce centralised authorisation across all entry points. |
| API11 | Resolve student identity and permitted scope server-side. |
| API12 | Require idempotent answer submissions. |
| API13 | Protect assignment edits against conflicting updates. |
| API14 | Revalidate permissions before event replay. |
| API15 | Preserve drafts across interruptions. |
| API16 | Process expensive textbook imports asynchronously. |
| API17 | Provide retrievable background processing status. |
| API18 | Apply configurable rate limits and provider concurrency controls. |
| API19 | Use consistent, localisable error codes. |
| API20 | Prevent exposure of unvalidated model output and internal reasoning. |
| API21 | Use direct application-service calls for internal communication. |
| API22 | Maintain backward-compatible contracts and regression tests. |
| API23 | Keep sensitive student information out of URLs and diagnostic logs wherever possible. |
| API24 | Avoid introducing a separate message broker until justified. |

### Frontend Architecture

Extend the existing Next.js workspace. Within WorkspaceRuntimeBoundary keep the shared chat and reading providers above the route pages. Inherit AppShell, WorkspaceSidebar, LayoutPageBar and the active Classic or Modern presentation. Adapt LearningDashboard, LearningCard and PracticeSession patterns while keeping academic outcomes server-controlled. CapabilityGate and route checks guide navigation. Enforce access on the backend, including direct resource requests.

#### Route and feature boundaries

Place thin route files in web/app/(workspace)/school/ and educational behaviour in web/features/school-learning/. Group API adapters, components, student and parent views, assignments, textbooks, exercises, mastery, hooks, state and types inside the feature. Promote reusable components to shared UI only when needed outside School Learning. Preserve generated contracts and existing dependency boundaries.

| Portal | Routes relative to /school |
|---|---|
| Landing | Resolve the authorised role at /school. |
| Student | /today, /assignments, /learn/[sessionId], /textbooks, /practice, /achievements |
| Parent | /parent, /parent/students, /parent/students/[id], /parent/textbooks, /parent/textbooks/import, /parent/assignments, /parent/assignments/new, /parent/recommendations, /parent/controls |

#### State ownership and recovery

Use existing hooks, Context and [React reducers](https://react.dev/reference/react/useReducer). Keep authentication and workspace selection with existing providers. The server owns permissions, assignments, source scope, time allowances, current exercise, confirmed drafts, academic evidence and rewards. The exercise component owns transient input, drawing strokes, translation visibility and panel state. Preserve these across source inspection, help and rotation. Use existing browser preferences for layout and theme. Keep provider credentials on the server. Full offline learning is outside the MVP.

ExerciseWorkspace composes the objective, progress, time, question and translation, optional visualisation, answer controls, help, textbook viewer, feedback and save status. Reuse shared API clients and TurnRuntimeClient. On reconnect, reauthorise before showing saved content. Reconcile the original submission ID before retrying.

```mermaid
stateDiagram-v2
    [*] --> Loading
    Loading --> Ready
    Ready --> Answering
    Answering --> Assistance
    Assistance --> Answering
    Answering --> Submitting
    Submitting --> Evaluating
    Evaluating --> Feedback
    Feedback --> Answering: Retry
    Feedback --> Ready: Next exercise
    Feedback --> Completed
    Submitting --> Recovering: Connection lost
    Evaluating --> Recovering: Connection lost
    Recovering --> Evaluating: Pending
    Recovering --> Feedback: Confirmed
    Recovering --> Answering: Draft restored
    Completed --> [*]
```

#### Input and performance

Evaluate existing components and native Canvas, Pointer Events, local stroke undo and redo, SVG and the existing mathematics renderer. Persist authorised drafts as structured strokes and protected attachments. Restrict recognition to approved backend processing. Provide accessible alternatives where educationally equivalent.

Load Today and assignment cards on entry and the exercise when a lesson opens. Use [Next.js lazy loading](https://nextjs.org/docs/app/guides/lazy-loading) through next/dynamic for optional drawing tools, viewers, visualisations, parent reporting and camera capture. Begin with bounded polling for active imports and visible parent progress. Evaluate event-driven refresh if required to meet the PRD.

#### Frontend decisions

| ID | Decision |
|---|---|
| FE01 | Retain Next.js App Router and React. |
| FE02 | Introduce /school within the workspace route group. |
| FE03 | Isolate implementation under features/school-learning. |
| FE04 | Preserve existing workspace layouts and themes. |
| FE05 | Reuse AppShell and WorkspaceSidebar. |
| FE06 | Maintain separate student and parent presentation surfaces. |
| FE07 | Reuse existing authentication and workspace providers. |
| FE08 | Reuse existing generated API contracts and HTTP clients. |
| FE09 | Reuse existing WebSocket transport and recovery mechanisms. |
| FE10 | Avoid duplicate runtime providers. |
| FE11 | Use React hooks and Context for local state. |
| FE12 | Use reducers for complex exercise state transitions. |
| FE13 | Keep academic and authorisation state authoritative on the server. |
| FE14 | Support automatic draft saving and recovery. |
| FE15 | Prevent duplicate answer submission after reconnection. |
| FE16 | Support typing, handwriting and drawing. |
| FE17 | Evaluate native browser capabilities before adding libraries. |
| FE18 | Lazy-load optional heavyweight components. |
| FE19 | Extend existing localisation for Finnish and English. |
| FE20 | Apply approved responsive design rules. |
| FE21 | Target WCAG 2.2 Level AA. |
| FE22 | Avoid persistent sensitive student data in browser storage. |
| FE23 | Clear protected state on account and workspace changes. |
| FE24 | Refresh imports and parent progress automatically. |
| FE25 | Preserve existing frontend dependency boundaries. |
| FE26 | Maintain component, integration and browser regression coverage. |

### Infrastructure & Deployment

**Household deployment.** Build the fork's existing Dockerfile for a single-container pilot with the Next.js frontend and FastAPI backend. Keep the existing full Compose stack, hardened Podman and source development paths available. The reviewed docker-compose.yml requires Redis, PocketBase and the sandbox runner to be healthy. Its host port mappings require review before using that stack for the household. The single-container option avoids making those sidecars a pilot prerequisite.

Route household browsers through one trusted HTTPS entry point with WebSocket upgrades. Keep the frontend (default 3782) and backend (default 8001) private behind it. Preserve the existing Next.js forwarding for /api/school and /ws. Verify HTTPS camera capture from an actual phone and WSS reconnects. Disable public internet exposure by default. Allow only authorised provider processing.

**Persistence.** The proposed data/school-learning/ tree contains school_learning.sqlite3, textbooks/{originals,pages,derived}, attachments, processing and exports. Resolve exact locations through the existing runtime path infrastructure during structure design. Keep the household store outside public assets and sandbox mounts. Enforce ownership and current guardian relationships on every access. Retain source associations and apply retention rules to derived and temporary files.

**Background processing.** Process photographs, PDFs, OCR, embeddings and expensive assignment preparation asynchronously. Check deterministic answers immediately, use durable turns for AI explanations, update mastery transactionally, reuse practice scheduling and run retention cleanup as scheduled maintenance. Where existing services lack durable job support, record job state in the database. Recover interrupted work on restart, bound retries and recheck permissions before dispatch.

```mermaid
stateDiagram-v2
    [*] --> Queued
    Queued --> Running
    Running --> Completed
    Running --> Failed
    Running --> AwaitingVerification
    AwaitingVerification --> Completed
    AwaitingVerification --> Queued: Corrected input
    Failed --> Queued: Authorised retry
    Queued --> Cancelled
    Running --> Cancelled
    Completed --> [*]
    Cancelled --> [*]
```

#### Infrastructure decisions

| ID | Decision |
|---|---|
| INF01 | Prioritise self-hosted household deployment. |
| INF02 | Build from the existing fork’s Dockerfile. |
| INF03 | Support a single-container MVP deployment. |
| INF04 | Preserve existing Docker Compose and Podman compatibility. |
| INF05 | Use a single browser-facing HTTPS entry point. |
| INF06 | Keep backend and internal service ports private. |
| INF07 | Preserve existing runtime configuration conventions. |
| INF08 | Require authentication for School Learning. |
| INF09 | Persist School Learning data on protected local volumes. |
| INF10 | Use one backend worker initially. |
| INF11 | Require existing Redis coordination for multiple backend workers. |
| INF12 | Reuse existing background processing mechanisms where suitable. |
| INF13 | Persist additional School Learning job state when necessary. |
| INF14 | Avoid mandatory external databases and message brokers. |
| INF15 | Extend existing health and readiness checks. |
| INF16 | Maintain privacy-preserving operational logs. |
| INF17 | Implement coordinated, encrypted backups. |
| INF18 | Test disaster recovery and migration restoration. |
| INF19 | Preserve existing development and deployment workflows. |
| INF20 | Require separate approval for new CI/CD infrastructure. |
| INF21 | Require regression testing before upstream adoption. |
| INF22 | Keep public internet exposure disabled by default. |
| INF23 | Scale infrastructure based on measured workloads. |
| INF24 | Preserve rollback capability for application and data changes. |

#### Backup and disaster recovery

Default to daily copies retained for seven days, weekly copies for four weeks and a pre-migration copy until upgrade verification succeeds. Apply parental retention settings. For filesystem copies, stop DeepTutor and related writers, including Partner processes, before copying. Validate restored data in isolation before enabling access or provider jobs.

| ID | Requirement |
|---|---|
| BK01 | Back up the entire private runtime data tree. |
| BK02 | Include external workspaces and hidden .deeptutor directories. |
| BK03 | Include the school database and source assets. |
| BK04 | Include identity and guardian relationships. |
| BK05 | Encrypt backups and restrict access. |
| BK06 | Coordinate backups for database consistency. |
| BK07 | Create a verified backup before migrations and upgrades. |
| BK08 | Test restoration in isolation. |
| BK09 | Apply configurable backup retention. |
| BK10 | Prevent restored backups from silently reactivating deleted data or revoked permissions. |

#### Monitoring and observability

Reuse readiness and logging infrastructure. Exclude answers, textbook content, sensitive profiles and provider credentials. No external analytics service is required.

| ID | Metric | Purpose |
|---|---|---|
| OM01 | API response latency | Identify slow operations. |
| OM02 | Exercise feedback latency | Protect responsiveness. |
| OM03 | AI provider latency | Identify external delays. |
| OM04 | Textbook processing status | Detect failed imports. |
| OM05 | Pending jobs | Detect stalled processing. |
| OM06 | Database contention | Evaluate SQLite suitability. |
| OM07 | Failed authorisation checks | Detect access problems. |
| OM08 | Learning save failures | Prevent progress loss. |
| OM09 | Duplicate submission handling | Verify integrity. |
| OM10 | Storage utilisation | Prevent capacity failures. |
| OM11 | Backup and restoration status | Verify recoverability. |

### Decision Priority Analysis

- **Critical before implementation** — Establish identity and guardian authority, protected storage, verified page scope, idempotent submissions and replay-safe access.
- **Important for the pilot** — Preserve shared workspace and runtime contracts, accessible inputs, background recovery, latency targets, monitoring and verified rollback.
- **Deferred** — Revisit PostgreSQL, additional workers, dedicated brokers and managed or orchestrated hosting only when measured workloads justify them.

### Decision Impact Analysis

1. Record baseline tests and extension boundaries. Verify the single-worker deployment and protected storage assumptions.
2. Connect existing identity and guardian records to school policy. Establish protected repositories, migration and restoration checks.
3. Build verified textbook ingestion, provider permission checks and assignment scope enforcement.
4. Connect REST submissions, durable tutoring turns and recovery to the same policy and evidence rules.
5. Integrate student and parent views, delayed reviews and reporting. Exercise concurrent family use and failure recovery before release.

**Dependencies.** Identity and current scope govern API calls, files, background work and replay. Submission identity links retry handling to evidence, mastery and rewards. Restore verification spans identity records, school data, external workspaces and current deletion and revocation state.

**Upstream compatibility.** Keep main at the original baseline. Review upstream changes on an integration branch and merge tested work into dev. Verify existing CLI, SDK and WebSocket contracts, authentication and guardian permissions, school database compatibility, scope, mastery, continuity, both layouts and restore procedures before adoption. Keep release and deployment explicit.

## Implementation Patterns & Consistency Rules

### Pattern Categories Defined

The seven categories below cover 91 decisions for School Learning. Preserve established upstream interfaces when extending them.

### Naming Patterns

| ID | Element | Convention and example |
|---|---|---|
| NC01 | Tables | Plural snake_case, exercise_attempts |
| NC02 | Columns | snake_case, student_id |
| NC03 | Foreign keys | `<entity>_id`, assignment_id |
| NC04 | Indexes | `idx_<table>_<fields>`, idx_exercise_attempts_student_id |
| NC05 | Python files | snake_case, assignment_service.py |
| NC06 | Python classes | PascalCase, AssignmentService |
| NC07 | Python functions | snake_case, create_assignment() |
| NC08 | REST resources | Plural lowercase, /api/school/assignments |
| NC09 | REST path parameters | Descriptive snake_case, {assignment_id} for the illustrative {id} above |
| NC10 | JSON fields | snake_case, mastery_level |
| NC11 | React components | PascalCase, ExerciseWorkspace.tsx |
| NC12 | TypeScript functions | camelCase, getAssignment() |
| NC13 | React hooks | useCamelCase, useLearningSession() |
| NC14 | Feature directories | kebab-case, school-learning/ |
| NC15 | Constants | UPPER_SNAKE_CASE, MAX_HINT_LEVEL |
| NC16 | School API errors | UPPER_SNAKE_CASE, ASSIGNMENT_SCOPE_CHANGED |

### Structure Patterns

| ID | Rule |
|---|---|
| ST01 | Keep FastAPI routers thin. |
| ST02 | Coordinate business operations in application services. |
| ST03 | Keep educational rules independent of HTTP and UI code. |
| ST04 | Isolate database access behind repositories. |
| ST05 | Reuse existing services through defined interfaces. |
| ST06 | Keep school-specific logic outside shared core modules wherever practical. |
| ST07 | Register routes and capabilities through existing module manifests. |
| ST08 | Avoid cycles and reverse-layer imports. |
| ST09 | Keep frontend route files thin. |
| ST10 | Organise frontend implementation by educational feature. |
| ST11 | Promote components to shared UI only when broadly reusable. |
| ST12 | Use existing generation workflows for generated files. |

Keep Python unit tests in tests/school_learning/ and integration tests in its integration/ directory. Under web/tests/ use *.test.ts for logic, *.spec.tsx for rendered components and *.audit.ts for browser journeys. Extend existing capability suites for regressions.

### Format Patterns

| ID | Data | Convention |
|---|---|---|
| DF01 | Resource IDs | Opaque identifiers compatible with existing services |
| DF02 | New API timestamps | ISO 8601 UTC |
| DF03 | Calendar dates | YYYY-MM-DD |
| DF04 | Time zones | IANA identifiers such as Europe/Helsinki |
| DF05 | Booleans | JSON true and false |
| DF06 | Optional fields | Preserve omission versus explicit null |
| DF07 | Duration | Explicit units such as duration_seconds |
| DF08 | Mastery | Integer 1–5 with untested represented separately |
| DF09 | Academic calculations | Deterministic values and explicit rounding rules |
| DF10 | Collections | Arrays or existing pagination conventions |
| DF11 | Languages | Existing i18n conventions |
| DF12 | Textbook references | Stable source and page identifiers |

Use direct typed success models and structured errors compatible with the shared API client. Localise messages and recovery actions by code.

### Communication Patterns

| ID | Rule |
|---|---|
| CM01 | Preserve WebSocket protocol 2.0. |
| CM02 | Use existing event types and compatible payloads. |
| CM03 | Persist durable events before delivery. |
| CM04 | Preserve submission IDs across retries. |
| CM05 | Resume from the existing replay cursor. |
| CM06 | A disconnect alone must never restart a turn. |
| CM07 | Validate educational content before student-facing delivery. |
| CM08 | Authorise replay and subsequent protected operations. |
| CM09 | Use immutable React state updates. |
| CM10 | Use explicit reducer actions for exercise transitions. |
| CM11 | Keep academic calculations authoritative on the backend. |
| CM12 | Emit capability results and costs exactly once. |

### Process Patterns

Keep loading states local so independent workspace activities remain available.

| ID | Situation | Response |
|---|---|---|
| ER01 | Invalid input | Return field-specific errors. |
| ER02 | Expired authentication | Require sign-in again. |
| ER03 | Revocation | Stop protected operations and clear inaccessible state. |
| ER04 | Assignment change | Reload current scope. |
| ER05 | Network interruption | Preserve the draft and reconnect. |
| ER06 | Lost acknowledgement | Retry with the original submission ID. |
| ER07 | Provider failure | Preserve progress and offer recovery. |
| ER08 | Invalid generated mathematics | Withhold output. |
| ER09 | Unreadable page | Request individual page correction. |
| ER10 | Database contention | Bound retries. |
| ER11 | Background failure | Persist failure state and recovery options. |
| ER12 | Unexpected exception | Return a safe message and log sanitised diagnostics. |

#### Educational rules

| ID | Rule |
|---|---|
| ED01 | Resolve permitted textbook scope on the server. |
| ED02 | Preserve original textbook page references. |
| ED03 | Validate mathematical correctness before presentation. |
| ED04 | Preserve Finnish originals when translating. |
| ED05 | Record translation separately from mathematical assistance. |
| ED06 | Count each qualifying independent first response once. |
| ED07 | Keep corrections distinct from original attempts. |
| ED08 | Apply the two-error adjustment rule in FR30. |
| ED09 | Apply the three-observation rule in FR44. |
| ED10 | Evaluate mastery with the approved five-level rubric. |
| ED11 | Preserve all eight evidence dimensions. |
| ED12 | Keep rewards independent of mastery calculations. |
| ED13 | Enforce time restrictions across devices. |
| ED14 | Require current parental processing permissions. |
| ED15 | Exclude AI companion functionality. |

### Enforcement Guidelines

| ID | Requirement for each implementation story |
|---|---|
| EN01 | Read the project context and architecture. |
| EN02 | Identify existing functionality before adding code. |
| EN03 | Reference applicable PRD requirements and architecture decisions. |
| EN04 | Limit changes to story scope. |
| EN05 | Test changed behaviour. |
| EN06 | Verify isolation and assignment boundaries where applicable. |
| EN07 | Regenerate contracts through existing scripts. |
| EN08 | Run applicable lint, type, unit and integration checks. |
| EN09 | Document justified deviations in the story and review. |
| EN10 | Obtain approval before adding dependencies or migrations. |
| EN11 | Preserve upstream compatibility. |
| EN12 | Update architecture documentation when an approved decision changes. |

After router changes rebuild the index. For schema changes export and regenerate contracts, then verify both stages.

```bash
uv run --no-sync python scripts/build_router_index.py
uv run --no-sync python scripts/export_frontend_contracts.py
npm --prefix web run contracts:generate
uv run --no-sync python scripts/export_frontend_contracts.py --check
npm --prefix web run contracts:check
```

### Pattern Examples

Example assignment response

```json
{"assignment_id":"asg_42","student_id":"stu_01","subject":"mathematics","grade":4,"primary_language":"fi","translation_language":"en","target_mastery_level":3,"daily_duration_seconds":900,"scope_mode":"strict","scope_version":1,"status":"published"}
```

Example conflict response (HTTP 409)

```json
{"detail":{"error_code":"ASSIGNMENT_SCOPE_CHANGED","message":"The assignment has changed.","retryable":false}}
```

| Use | Avoid |
|---|---|
| guardian_can_access() plus school policy | Duplicate guardian identities |
| Shared API client and generated contracts | Independent clients and hand-copied schemas |
| TurnApplicationService | Direct provider calls from routes |
| Verified evidence and server-resolved scope | XP-derived mastery or browser-controlled page permissions |
| Existing workspace providers and UI | Duplicate runtime providers and extra frameworks |
| Project-local dependencies | Global tool installations |

## Project Structure & Boundaries

### Complete Project Directory Structure

Implement School Learning as a dedicated module with ID school-learning, Python package deeptutor.school_learning, API prefix /api/school and workspace route /school. The target tree below groups sibling files in braces. Create files incrementally with their stories. Confirm distribution ownership and dependencies against the existing module builder.

```text
deeptutor/
  modules/manifests/school-learning.json
  api/routers/school_learning/
    {__init__,students,controls,textbooks,assignments,sessions,attempts,reports}.py
  school_learning/
    {__init__,service,config,errors}.py
    contracts/{students,textbooks,assignments,exercises,reports}.py
    application/{student,textbook,assignment,session,assessment,reporting}_service.py
    domain/{models,assignment_scope,learning_time,mastery,evidence,adaptation,misconception,retention,rewards}.py
    security/{authorisation,permissions,processing_consent,privacy}.py
    storage/{database,repositories,assets,migration}.py
    storage/migrations/001_initial.sql
    integrations/{guardians,knowledge,reading,practice,mastery,visualisation,providers}.py
    ingestion/{photographs,pdf,recognition,verification}.py
    validation/{mathematics,source_grounding,age_appropriateness}.py
    jobs/{coordinator,ingestion,preparation,cleanup}.py
    prompts/{fi,en}/
  {learning,multi_user,services,runtime,app}/   existing integration points

web/
  app/(workspace)/school/
    layout.tsx
    page.tsx
    {today,assignments,learn/[sessionId],textbooks,practice,achievements}/page.tsx
    parent/page.tsx
    parent/{students,students/[id],textbooks,textbooks/import,assignments,assignments/new,recommendations,controls}/page.tsx
  features/school-learning/
    index.ts
    {api,components,student,parent,assignments,textbooks,exercises,mastery,hooks,state,types}/
  locales/{en,fi}/app.json
  {contracts,shared,components}/               existing infrastructure

tests/school_learning/
  conftest.py
  test_{authorisation,assignment_scope,learning_time,mastery,evidence,adaptation,rewards,mathematics}.py
  integration/test_{guardian_access,textbook_ingestion,scope_enforcement,submission_replay,provider_failure,data_retention,migrations,family_concurrency}.py
web/tests/
  school-learning-{api,state}.test.ts
  school-learning-{exercise,parent}.spec.tsx
  school-learning-{access,student,parent}.audit.ts
docs-for-dev/SCHOOL_LEARNING.md
```

### Architectural Boundaries

| ID | Boundary |
|---|---|
| SB01 | API routers delegate to application services. |
| SB02 | Application services coordinate domain rules and persistence. |
| SB03 | Educational domain logic stays independent of FastAPI. |
| SB04 | Domain calculations stay independent of model providers. |
| SB05 | Repositories own School Learning database access. |
| SB06 | Integration adapters isolate upstream dependencies. |
| SB07 | Shared core packages stay independent of school-specific implementations. |
| SB08 | Web components access backend services through approved contracts. |
| SB09 | Authentication and authorisation remain server-enforced. |
| SB10 | AI tutoring continues through the shared turn architecture. |
| SB11 | Runtime and service layers cannot import API routers. |
| SB12 | Module registration respects existing packaging and import boundaries. |

### Requirements to Structure Mapping

| Requirements | Backend ownership | Frontend ownership |
|---|---|---|
| FR01–06 | student_service, security | parent/ |
| FR07–13 | textbook_service, ingestion | textbooks/ |
| FR14–20 | assignment_service, assignment_scope | assignments/ |
| FR21–28 | session_service, validation, integrations | exercises/ |
| FR29–33 | adaptation, misconception | exercises/ |
| FR34–38 | mastery, evidence, retention | mastery/ |
| FR39–42 | rewards | mastery/, student/ |
| FR43–45 | reporting_service | parent/ |
| FR46 | session_service, storage, shared runtime | hooks/, state/ |

| Feature directory | Approved UX component responsibilities |
|---|---|
| student/ | TodayAssignmentCard, SessionSummary, ReviewCard |
| parent/ | StudentProfileEditor, ParentalControlsPanel, FamilyOverview, LearningRecommendationCard |
| assignments/ | AssignmentEditor, AssignmentPreview, AssignmentProgress |
| textbooks/ | TextbookImporter, PageVerificationGrid, TextbookScopeSelector, TextbookSourceViewer |
| exercises/ | ExerciseWorkspace, AnswerInput, ProgressiveHelp, AnswerFeedback, TranslationPanel, MathVisualisation |
| mastery/ | MasteryIndicator, AchievementBadge |
| components/ | LearningObjective, LearningTimeIndicator, SaveStatus, ScopeIndicator |

### Integration Points

The school UI uses REST for records and the shared turn runtime for tutoring. Both paths apply school authorisation and current scope before accessing domain services, repositories or providers. Adapters connect to existing guardian, knowledge, reading, practice, mastery and visualisation services. Evaluate deeptutor/learning/ assessment, grading, lesson_evidence, review_strategy, scheduler, teaching, visual_practice and storage for reuse. Keep the existing recency-weighted 0–1 mastery score intact. Evaluate the five school levels and eight evidence dimensions separately in the school domain.

### File Organization Patterns

Keep Python dependency metadata in pyproject.toml and manifests, web dependencies in web/package.json and generated contracts in web/contracts/. Use existing runtime settings and protected data/school-learning/ storage. Keep private assets outside static web files. Use synthetic learners and textbooks in tests and stub providers unless explicitly authorised for integration testing.

### Development Workflow Integration

Use the existing source workflow, Dockerfile, Compose and container paths, and checks under .github/workflows/. Document developer integration in docs-for-dev/SCHOOL_LEARNING.md. Limit shared edits to module registration, workspace navigation, localisation and necessary guardian extensions. Preserve the existing turn engine wherever possible and keep existing storage schemas intact. Disabling School Learning must preserve normal DeepTutor operation and retain school records for authorised reactivation under the retention policy.

## Architecture Validation Results

### Coherence Validation

**Decision compatibility.** The self-hosted pilot retains the existing workspace, identity infrastructure and shared turn protocol. REST owns academic submissions, while tutoring turns provide validated support. Only the school application service commits school evidence and rewards. The school database stores references to external records without assuming cross-store atomicity.

**Pattern consistency.** The 91 rules and SB01–SB12 give implementers shared names, formats, failure behaviours and dependency boundaries. The following resolutions govern details previously left open. They are design requirements. Runtime verification remains part of implementation.

**Structure alignment.** A temporary candidate manifest passed the existing catalog’s schema, dependency and cycle checks. The build ownership helper assigned the proposed school migration and router to school-learning while retaining the existing owners of auth, mastery and practice. No module was installed or built.

### Requirements Coverage Validation

All 46 functional requirements map to the nine groups in the [structure mapping](#requirements-to-structure-mapping). All 26 proposed UX components have an owner. Epics and stories remain to be written. The [PRD](prd.md) remains authoritative for acceptance thresholds and exclusions.

| Non-functional requirements | Architectural support and required proof |
|---|---|
| NFR01–07, NFR28 | Use WA15–21 and the PRD trial procedure for single-user and concurrent family workloads. Record failures, provider time and database contention. |
| NFR08–14 | AS01–25, AV02, AV04, AV08 and AV12 govern access, privacy, transport and lifecycle. Test sibling isolation, account switching and revoked processing. |
| NFR15–20 | AV03, AV05, AV09 and AV15–16 require recognition and source checks, verified mathematics, safe explanations and independent evidence. |
| NFR21–24 | DI09–12, AV04, AV06 and AV13–14 cover recovery, submission identity, provider failures and time integrity. |
| NFR25–27 | FE16–26 and the UX acceptance matrix govern browser, touch, keyboard, screen reader and parent efficiency checks. |
| NFR29–30 | AV01 and AV12 require packaging, contract, baseline regression and isolated upgrade and restoration tests. |

### Implementation Readiness Validation

The approved architecture supports story planning. First prove module ownership, isolation and recovery with synthetic data. Keep protected learning operations unavailable when required identity, permissions, source checks or validated evidence cannot be established. Retain the Step 3 versions as a baseline snapshot and record the actual runtime for release tests.

### Gap Analysis Results

The review identified four critical design gaps (AV01–04) and twelve important clarifications (AV05–16). Each has a decision and verification condition below. A design resolution does not establish a passing release test.

### Validation Issues Addressed

#### Critical decisions

**AV01 — Module ownership.** Use schema version 1, ID school-learning and distribution deeptutor-school-learning. Own only deeptutor/school_learning and deeptutor/api/routers/school_learning in the Python manifest. Keep the web bundle with its existing owner. Require server, knowledge, parsing, questions and mastery. Declare reading, books, visualize and providers optional and resolve them lazily. Include web and the integrations needed for all approved journeys in the pilot deployment. Check readiness for each task and report missing integrations without bypassing the required learning checks. Register the router with authenticated policy at /api/school and enforce AS01 independently of host defaults. Test source and wheel ownership, navigation, enable/disable, intact data and unchanged CLI, SDK and web routes. Avoid import-time dependencies on the school module in shared core.

**AV02 — Active access and replay.** Associate protected turns and sessions with the learner, assignment and scope version on the server. Apply the same school policy to commands, session and turn subscriptions, asset reads, queued work and every protected delivery, including buffered and replayed events. Resolve current role, link, operation permission and scope at delivery. Cancel affected subscriptions and discard pending protected output on revocation. Reject stale or unresolvable output and refresh authorised state. Test an open socket, reconnect and history after unlinking, role removal and narrowing a page range. Other authorised relationships must continue to work.

**AV03 — Educational validation.** Before storage as a deliverable event or display, validate each independently meaningful portion against current scope, verified source references, mathematical correctness, age suitability and child safety. Hold dependent fragments until the whole necessary context passes. Check answers and diagrams against deterministic rules and reviewed equivalents where applicable. A model’s own approval is insufficient. Withhold uncertain, contradictory or unsafe output. Permit at most one authorised regeneration per failed item before offering safe recovery. A labelled error puzzle may show a deliberate error only with a verified correct key. Test streaming and replay with invalid early and late fragments.

**AV04 — Store reconciliation.** Existing stores own users, links, source materials and durable turn history. School storage owns school permissions, verified page mappings, assignments, attempts, mastery, rewards and time. Use stable IDs and versioned references across stores. Commit related academic changes and any pending cross-store work together in school storage. Reconcile outstanding work idempotently at restart and before dependent operations. Fail closed on missing ownership or conflicting versions. Block deleted records immediately, track removal of assets and derived inputs, and test interruption at each store boundary. Use AV12 for restoration.

#### Important decisions

**AV05 — Mastery evidence contract.** Evaluate per objective with a stored rubric version, problem identity, assistance before first response and actual assessment time. ML1 measures accuracy, ML2 reasoning, ML3 unfamiliar application, ML4 independence, ML5 retention, ML6 consistency, ML7 coverage and ML8 misconception correction. Apply the [PRD rubric](prd.md#five-mastery-levels) cumulatively. Record highest demonstrated level, latest result and outstanding checks separately.

| Level | Deterministic acceptance boundary |
|---|---|
| 1 Remember | Two correct independent recalls on distinct prompts (ML1, ML4, ML6). |
| 2 Understand | One valid independent explanation in words or an equivalent drawing (ML2, ML4). |
| 3 Apply | Wait for four distinct familiar problems. Require at least three independent correct first responses in the latest four (ML1, ML4, ML6). |
| 4 Advanced | Two distinct unfamiliar problems each solved independently with correct reasoning (ML2–ML4). |
| 5 Deep mastery | Require independent teach-back and at least four independent successes on five fresh delayed problems seven days after Level 4 (ML1–ML6, ML8). |

**Observed attempts (FR36).** For the observed pilot only, let the authorised linked parent match a local evaluation sheet to the learner’s first submissions using server-issued opaque attempt IDs. Story 6.1 supplies a local parent evaluation view as part of the pilot harness, independent of the Epic 7 dashboard. Show problem labels and attempt references only within the authorised session. The evaluator accepts only the ID and a yes/no/unsure prior-teaching flag. Check current access, ownership, collection permission and expiry before applying it. Reject mismatched or revoked access. Keep the sheet local, outside provider payloads, and discard it after reconciliation. Apply retention and deletion to the resulting evidence. Replaying a match is idempotent. Hold independence-dependent credit until resolved. A negative flag cannot override recorded mathematical help. Apply the [observed evidence rules](prd.md#measurement-plan-for-families) before updating mastery, observations or awards.

Translation alone preserves independence. Mathematical hints, worked solutions or adult teaching before response make the attempt assisted. Count assisted successes as zero independent successes in the applicable window. Corrections record ML8 and invite a fresh problem. Exclude duplicate replies, XP and self-reports. Mark ambiguous evidence unresolved and missed checks untested. Keep the two- or three-day pilot check separate and report late results with actual delay. For ML7 show assessed versus assigned objectives and name untested ones. Every objective must meet the target. Test each threshold just below and at qualification, including a later mistake that prompts review without erasing prior achievement.

**AV06 — Learning time.** Use server timestamps and the union of active intervals across devices per learner and applicable daily allowance. Record the configured IANA zone, split at local midnight and expire inactive intervals after a bounded heartbeat window. Recheck the ledger on resume and before continuing. Test overlapping sessions, daylight-saving changes, refresh and all three time modes.

**AV07 — Finnish localisation.** Register Finnish resources through the existing i18n loader and language normalization. Follow docs-for-dev/I18N.md for catalog completeness, date formatting, backend language contracts and picker registration before exposing a global locale. Keep interface language, Finnish educational prompts and optional English translation independent. Test Finnish characters, fraction notation, missing keys, status messages and answer preservation. Never silently substitute English for the Finnish original.

**AV08 — Private pages.** Apply noindex to private school routes and deny anonymous access to protected content, including direct routes, files and previews. Test anonymous crawler requests and account switching with browser history. Indexing directives provide no authorisation.

**AV09 — Child safety.** Include reviewed Finnish and English cases for harmful, ambiguous and age-inappropriate output. Require zero unsafe items displayed, including hints, visual explanations and replay. Reject unsafe fragments before delivery.

**AV10 — Rewards.** Apply the [pilot rewards](prd.md#engagement-and-motivation) in the school submission transaction. Enforce uniqueness per learner, objective and award type across distinct submissions as well as retries. Store the qualifying evidence reference. The improvement grants 10 XP and the explained correction grants one badge with zero XP. Test concurrent qualifying submissions and restart against the same balance. Missing a day or stopping on time never reduces earned rewards or prompts recovery of a streak. Test that changing XP cannot change academic evidence.

**AV11 — Observations.** Apply FR44 per objective to distinct independent first responses in the rolling seven-day window. Show observed behaviour and one practical recommendation. Prohibit diagnoses or inferred disabilities. Test one, two and three observations, replay and expired evidence.

**AV12 — Restore safety.** Maintain a protected, independently recoverable history of revocations and deletion markers with minimal opaque identifiers. Restore offline with provider dispatch disabled. Reconcile the snapshot with the latest authoritative permissions, deletions and retention expiry before reopening access. Quarantine affected records if currency cannot be established. Test restoring a backup taken before deletion and unlinking. Verify derived data and queued requests remain blocked.

**AV13 — Durable jobs.** Claim each job with an atomic conditional update, owner token and expiring lease. Require that token for renewal and completion. Reclaim expired jobs after checking current authorisation, scope and cancellation. Deduplicate effects by job and operation ID. Allow up to three total attempts for transient infrastructure failures with backoff. AV03 separately limits content regeneration. Stop retries on cancellation, permanent failure, permission loss or uncertain external side effects pending reconciliation. Test worker loss and stale completions.

**AV14 — SQLite readiness.** Record the linked SQLite version and journal settings. Gate concurrent WAL use on an upstream fix or documented vendor backport for applicable WAL defects. Otherwise use rollback journaling and serialised short writes for the school database. Verify crash recovery, contention, duplicate prevention and PRD latency under the family workload before rollout. Redis coordination alone does not remove SQLite write limits.

**AV15 — Source uncertainty.** Block affected content from generation and retrieval until verification. Identify the printed page and uncertain region, allow targeted recapture, and invalidate dependent material when corrected. Test unreadable denominators, duplicate pages and an excluded neighbouring page.

**AV16 — Independent reasoning.** The first mathematical help action gives a prompt or hint without the solution. Ask for missing reasoning before attributing a misconception. Test Finnish and translated hints, diagram labels and accessible descriptions for answer leakage. Apply FR30 only to qualifying independent errors.

### Architecture Completeness Checklist

- [x] Context, scope, project constraints and cross-cutting concerns recorded.
- [x] Baseline versions, critical decisions, interfaces and performance targets documented.
- [x] Naming, structure, data, communication, recovery and educational rules defined.
- [x] Target module, ownership, integration points, test locations and requirements mapped.
- [x] All 16 findings have explicit design resolutions and verification conditions.
- [ ] Implementation, migration, security, accessibility, performance and deployment checks remain release work.

### Architecture Readiness Assessment

**Ready for epic and story planning.** Confidence is medium-high for architectural coherence. The strongest foundations are shared runtime reuse, explicit school policy and separate academic evidence. The main release risks are live revocation, educational correctness, storage recovery and concurrency. Keep future scaling decisions evidence-driven.

### Implementation Handoff

Use this document and the PRD together. Reference decision IDs in stories, apply the pattern and boundary rules, and record deviations for review. Start with a synthetic baseline, manifest ownership, source and wheel checks, and module disablement. Confirm authorisation and recovery before processing student content. Keep dependency changes, migrations, CI/CD changes and deployment subject to separate approval.
