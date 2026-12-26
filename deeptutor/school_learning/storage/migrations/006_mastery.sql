-- A stable sequence disambiguates two answers accepted at the same clock instant.
CREATE TABLE school_evidence (
    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
    attempt_id TEXT NOT NULL UNIQUE,
    student_id TEXT NOT NULL REFERENCES school_students(student_id) ON DELETE CASCADE,
    assignment_id TEXT NOT NULL REFERENCES school_assignments(assignment_id) ON DELETE CASCADE,
    scope_version INTEGER NOT NULL,
    objective_id TEXT NOT NULL REFERENCES school_assignment_objectives(objective_id) ON DELETE CASCADE,
    session_id TEXT NOT NULL,
    problem_id TEXT NOT NULL,
    assessed_at TEXT NOT NULL,
    rubric_version INTEGER NOT NULL,
    kind TEXT NOT NULL,
    family TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    label TEXT NOT NULL,
    correct INTEGER CHECK (correct IN (0,1)),
    reasoning INTEGER CHECK (reasoning IN (0,1)),
    translated INTEGER NOT NULL CHECK (translated IN (0,1)),
    helped INTEGER NOT NULL CHECK (helped IN (0,1)),
    observed INTEGER NOT NULL CHECK (observed IN (0,1)),
    teaching TEXT CHECK (teaching IN ('yes','no','unsure','conflict')),
    misconception TEXT,
    correction_of TEXT,
    UNIQUE (student_id, objective_id, attempt_id),
    FOREIGN KEY (student_id, objective_id, correction_of)
        REFERENCES school_evidence(student_id, objective_id, attempt_id) ON DELETE CASCADE
);

CREATE INDEX school_evidence_history ON school_evidence(student_id, assessed_at, sequence);
CREATE INDEX school_evidence_scope ON school_evidence(student_id, assignment_id, scope_version, objective_id);

CREATE TABLE school_observation_requests (
    student_id TEXT NOT NULL REFERENCES school_students(student_id) ON DELETE CASCADE,
    assignment_id TEXT NOT NULL REFERENCES school_assignments(assignment_id) ON DELETE CASCADE,
    scope_version INTEGER NOT NULL,
    parent_id TEXT NOT NULL,
    requested_at TEXT NOT NULL,
    PRIMARY KEY (student_id, assignment_id)
);
