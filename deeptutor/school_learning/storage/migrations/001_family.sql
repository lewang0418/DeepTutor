-- Local identities live in DeepTutor. Here we retain stable references only.
CREATE TABLE school_installation (
    instance_id TEXT PRIMARY KEY NOT NULL
);
INSERT INTO school_installation VALUES (lower(hex(randomblob(16))));
CREATE TABLE school_parents (
    parent_id TEXT PRIMARY KEY NOT NULL
);
CREATE TABLE school_students (
    student_id TEXT PRIMARY KEY NOT NULL,
    preferences TEXT NOT NULL DEFAULT '{}',
    controls TEXT NOT NULL DEFAULT '{}',
    revision INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE school_links (
    parent_id TEXT NOT NULL REFERENCES school_parents ON DELETE CASCADE,
    student_id TEXT NOT NULL REFERENCES school_students ON DELETE CASCADE,
    relationship_id TEXT NOT NULL UNIQUE,
    permissions TEXT NOT NULL,
    original_permissions TEXT,
    PRIMARY KEY (parent_id, student_id)
);
-- The durable school decision precedes the compare-and-set in the host store.
CREATE TABLE school_grant_sync (
    relationship_id TEXT PRIMARY KEY NOT NULL REFERENCES school_links(relationship_id) ON DELETE CASCADE,
    previous TEXT NOT NULL,
    intended TEXT NOT NULL
);
CREATE TABLE school_provisioning (
    parent_id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    student_id TEXT NOT NULL UNIQUE,
    username TEXT NOT NULL,
    completed INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (parent_id, request_id)
);
CREATE TABLE school_events (
    student_id TEXT NOT NULL REFERENCES school_students ON DELETE CASCADE,
    event_id TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('progress','reasoning','diagram')),
    value TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    PRIMARY KEY (student_id, event_id)
);
CREATE INDEX idx_school_events_student_time ON school_events(student_id, occurred_at);
CREATE TABLE school_audit (
    event_id TEXT PRIMARY KEY NOT NULL,
    actor_id TEXT NOT NULL,
    target_id TEXT NOT NULL,
    action TEXT NOT NULL,
    occurred_at TEXT NOT NULL
);
CREATE TABLE school_deletions (
    student_id TEXT PRIMARY KEY NOT NULL,
    deleted_at TEXT NOT NULL,
    pending INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE school_consents (
    student_id TEXT NOT NULL REFERENCES school_students ON DELETE CASCADE,
    purpose TEXT NOT NULL,
    parent_id TEXT NOT NULL,
    relationship_id TEXT NOT NULL,
    binding TEXT NOT NULL,
    PRIMARY KEY (student_id, purpose)
);
