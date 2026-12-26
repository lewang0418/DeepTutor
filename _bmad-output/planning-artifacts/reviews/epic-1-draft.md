# Epic 1 batch review

Draft for review only. Story 1.1 is included for a single approval decision. Stories 1.2–1.11 follow it in implementation order.

[Requirements inventory](../epics.md) · [PRD](../prd.md) · [Architecture](../architecture.md) · [UX specification](../ux-design-specification.md)

## Epic 1: Secure Family Learning Environment

Alex can create separate learning spaces, exercise parental controls and recover family records safely. Emma can enter only her own authorised workspace. This epic covers UJ01 and FR01–06.

**Scope for all stories.** Use synthetic accounts, isolated storage and stubbed providers. Introduce only the records needed by the current story. Require separate approval before migrations or dependency changes. For each storage change, test upgrade, restart and rollback on a disposable copy. Preserve the existing application outside School Learning. Check changed UI in Classic and Modern with keyboard, touch and accessible errors. Guard every school operation on the server. Keep tests for these controls as later epics add real assignments, attempts and provider jobs.

**Review assumptions.** For the self-hosted pilot, use existing local identities and guardian records. A parent creating a new child receives an initial link limited to that child. The administrator controls linking an existing child. The first parent landing page can list authorised profiles before Epic 7 adds reports. Where later activities are unavailable, test the current policy with synthetic records or a preview of the effective settings.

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
