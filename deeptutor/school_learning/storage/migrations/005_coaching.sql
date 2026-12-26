-- A current teaching step is needed even when long-term progress is disabled.
-- Neither the learner's answer nor their reasoning is duplicated in this state.
CREATE TABLE school_lesson_guidance (
    session_id TEXT PRIMARY KEY REFERENCES school_lesson_sessions(session_id) ON DELETE CASCADE,
    difficulty TEXT NOT NULL DEFAULT 'standard' CHECK(difficulty IN ('standard','simpler')),
    last_error TEXT,
    last_error_at TEXT,
    planned_after TEXT,
    step TEXT CHECK(step IN ('simpler','return','fresh')),
    updated_at TEXT NOT NULL
);
-- A session-local set prevents recycling a problem after opt-out discards old exercises.
CREATE TABLE school_lesson_variants (
    session_id TEXT NOT NULL REFERENCES school_lesson_sessions(session_id) ON DELETE CASCADE,
    problem_id TEXT NOT NULL,
    issued_at TEXT NOT NULL,
    PRIMARY KEY (session_id, problem_id)
);

ALTER TABLE school_help_turns ADD COLUMN delivered INTEGER NOT NULL DEFAULT 0;

-- The opaque link prevents an in-progress correction becoming a new first
-- response when the original has reached its retention boundary.
ALTER TABLE school_exercises ADD COLUMN first_attempt_id TEXT;
UPDATE school_exercises SET first_attempt_id=(
    SELECT COALESCE(a.correction_of, a.attempt_id)
    FROM school_lesson_attempts a WHERE a.exercise_id=school_exercises.exercise_id
    ORDER BY a.rowid LIMIT 1
);
