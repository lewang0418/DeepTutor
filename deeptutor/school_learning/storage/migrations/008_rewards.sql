-- A balance is the sum of currently permitted improvements. Never maintain a second counter.
CREATE TABLE school_rewards (
    student_id TEXT NOT NULL REFERENCES school_students(student_id) ON DELETE CASCADE,
    objective_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    attempt_id TEXT NOT NULL,
    supported_by TEXT,
    xp INTEGER NOT NULL,
    PRIMARY KEY (student_id, objective_id, kind),
    FOREIGN KEY (student_id, objective_id, attempt_id)
        REFERENCES school_evidence(student_id, objective_id, attempt_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id, objective_id, supported_by)
        REFERENCES school_evidence(student_id, objective_id, attempt_id) ON DELETE CASCADE,
    CHECK (
        (kind='improvement' AND xp=10 AND supported_by IS NOT NULL AND supported_by<>attempt_id)
        OR (kind='correction' AND xp=0 AND supported_by IS NULL)
    )
);
