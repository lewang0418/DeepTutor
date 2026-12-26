-- Only opaque region coordinates and revisions are copied into an assignment.
-- The authoritative verified text and image remain in the private textbook.
CREATE TABLE school_assignments (
    assignment_id TEXT PRIMARY KEY,
    student_id TEXT NOT NULL REFERENCES school_students(student_id) ON DELETE CASCADE,
    book_id TEXT NOT NULL,
    parent_id TEXT NOT NULL,
    relationship_id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    fingerprint TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('draft','published')),
    version INTEGER NOT NULL CHECK(version > 0),
    scope_version INTEGER NOT NULL CHECK(scope_version >= 0),
    plan TEXT NOT NULL,
    scope TEXT NOT NULL,
    zone TEXT NOT NULL DEFAULT 'Europe/Helsinki',
    created_at TEXT NOT NULL,
    published_at TEXT,
    publisher_id TEXT,
    last_confirmation TEXT,
    FOREIGN KEY(book_id,student_id) REFERENCES school_books(book_id,student_id) ON DELETE CASCADE,
    UNIQUE(parent_id,request_id)
);
CREATE INDEX school_assignments_by_learner ON school_assignments(student_id,status);

CREATE TABLE school_assignment_objectives (
    objective_id TEXT PRIMARY KEY,
    assignment_id TEXT NOT NULL REFERENCES school_assignments(assignment_id) ON DELETE CASCADE,
    goal TEXT NOT NULL,
    concept TEXT NOT NULL CHECK(concept IN ('unit_comparison','equivalence')),
    target INTEGER NOT NULL CHECK(target BETWEEN 1 AND 5),
    recall_days INTEGER NOT NULL CHECK(recall_days IN (2,3)),
    UNIQUE(assignment_id,concept)
);

CREATE TABLE school_assignment_previews (
    preview_id TEXT PRIMARY KEY,
    assignment_id TEXT NOT NULL REFERENCES school_assignments(assignment_id) ON DELETE CASCADE,
    parent_id TEXT NOT NULL,
    relationship_id TEXT NOT NULL,
    version INTEGER NOT NULL,
    scope TEXT NOT NULL,
    plan TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(assignment_id, parent_id)
);

-- All devices on one assignment share a single accounted-through instant.
-- Keep civil-day totals in milliseconds to avoid rounding down short sessions.
CREATE TABLE school_activity_clock (
    assignment_id TEXT PRIMARY KEY REFERENCES school_assignments(assignment_id) ON DELETE CASCADE,
    accounted_ms INTEGER NOT NULL
);
CREATE TABLE school_activity_devices (
    assignment_id TEXT NOT NULL REFERENCES school_assignments(assignment_id) ON DELETE CASCADE,
    device_id TEXT NOT NULL,
    last_seen_ms INTEGER NOT NULL,
    PRIMARY KEY (assignment_id,device_id)
);
CREATE TABLE school_activity_days (
    assignment_id TEXT NOT NULL REFERENCES school_assignments(assignment_id) ON DELETE CASCADE,
    day TEXT NOT NULL,
    used_ms INTEGER NOT NULL CHECK(used_ms>=0),
    continued INTEGER NOT NULL DEFAULT 0 CHECK(continued IN (0,1)),
    PRIMARY KEY(assignment_id,day)
);

-- Keep only opaque markers and the latest irreversible expiry cutoff. A later
-- opt-in must not enable an old backup to reintroduce a child’s cleared work.
CREATE TABLE school_privacy_limits (
    student_id TEXT NOT NULL REFERENCES school_students(student_id) ON DELETE CASCADE,
    category TEXT NOT NULL CHECK(category IN ('progress','reasoning','diagram','expiry')),
    marker TEXT NOT NULL,
    PRIMARY KEY (student_id, category)
);
