-- All private lesson state cascades from the learner and the specific assignment.
CREATE TABLE school_lesson_sessions (
    session_id TEXT PRIMARY KEY,
    student_id TEXT NOT NULL REFERENCES school_students(student_id) ON DELETE CASCADE,
    assignment_id TEXT NOT NULL REFERENCES school_assignments(assignment_id) ON DELETE CASCADE,
    scope_version INTEGER NOT NULL,
    objective_id TEXT NOT NULL REFERENCES school_assignment_objectives(objective_id) ON DELETE CASCADE,
    kind TEXT NOT NULL,
    plan TEXT NOT NULL,
    observed INTEGER NOT NULL DEFAULT 0,
    paused INTEGER NOT NULL DEFAULT 0,
    finished INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE UNIQUE INDEX idx_school_lesson_sessions_active
    ON school_lesson_sessions(student_id, assignment_id, scope_version, objective_id, kind)
    WHERE finished = 0;

CREATE TABLE school_exercises (
    exercise_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES school_lesson_sessions(session_id) ON DELETE CASCADE,
    position INTEGER NOT NULL,
    problem_id TEXT NOT NULL,
    problem TEXT NOT NULL,
    page_id TEXT NOT NULL,
    revision INTEGER NOT NULL,
    draft_revision INTEGER NOT NULL DEFAULT 0,
    draft TEXT NOT NULL DEFAULT '{}',
    translated INTEGER NOT NULL DEFAULT 0,
    helped INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL,
    UNIQUE(session_id, position)
);
CREATE TABLE school_lesson_attempts (
    attempt_id TEXT PRIMARY KEY,
    exercise_id TEXT NOT NULL REFERENCES school_exercises(exercise_id) ON DELETE CASCADE,
    submission_id TEXT NOT NULL,
    digest TEXT NOT NULL,
    response TEXT NOT NULL,
    outcome TEXT NOT NULL,
    -- Opaque reference survives expiry of an older first answer.
    correction_of TEXT,
    created_at TEXT NOT NULL,
    UNIQUE(exercise_id, submission_id)
);
CREATE UNIQUE INDEX idx_school_lesson_attempts_first
    ON school_lesson_attempts(exercise_id) WHERE correction_of IS NULL;

-- Only references to independently validated fragments are durable. No raw provider text.
CREATE TABLE school_help_turns (
    turn_id TEXT PRIMARY KEY,
    exercise_id TEXT NOT NULL REFERENCES school_exercises(exercise_id) ON DELETE CASCADE,
    submission_id TEXT NOT NULL,
    action TEXT NOT NULL,
    status TEXT NOT NULL,
    dispatches INTEGER NOT NULL DEFAULT 0,
    fencing_token INTEGER,
    created_at TEXT NOT NULL,
    UNIQUE(exercise_id, submission_id)
);
CREATE UNIQUE INDEX idx_school_help_active
    ON school_help_turns(exercise_id) WHERE status = 'running';
CREATE TABLE school_help_events (
    turn_id TEXT NOT NULL REFERENCES school_help_turns(turn_id) ON DELETE CASCADE,
    seq INTEGER NOT NULL,
    fragment TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY(turn_id, seq)
);
