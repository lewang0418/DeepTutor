# Epic 2 batch review

Draft for approval · [Requirements inventory](../epics.md) · [Pilot protocol](../prd.md#pilot-review-protocol) · [Architecture](../architecture.md) · [UX](../ux-design-specification.md)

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
