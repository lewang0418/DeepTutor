"""Private assignment documents and optimistic publication checkpoints."""

from hashlib import sha256
from sqlite3 import Connection, Row

from pydantic import TypeAdapter

from deeptutor.school_learning.contracts.assignments import (
    AssignmentObjective,
    AssignmentPlan,
    NewAssignment,
    RegionRef,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database

_INDEX: TypeAdapter[list[RegionRef]] = TypeAdapter(list[RegionRef])


def regions(row: Row) -> list[RegionRef]:
    return _INDEX.validate_json(row["scope"])


def _encode(keys: list[RegionRef]) -> str:
    return _INDEX.dump_json(keys).decode()


def load(db: Connection, assignment_id: str) -> Row:
    row = db.execute(
        "SELECT * FROM school_assignments WHERE assignment_id=?", (assignment_id,)
    ).fetchone()
    if not row:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return row


def collection(db: Connection, student_id: str, *, published_only: bool) -> list[Row]:
    return db.execute(
        """SELECT * FROM school_assignments WHERE student_id=?
                       AND (NOT ? OR status='published') ORDER BY created_at DESC,assignment_id""",
        (student_id, published_only),
    ).fetchall()


def relationship(db: Connection, actor: str, student_id: str) -> str:
    record = db.execute(
        "SELECT relationship_id FROM school_links WHERE student_id=? AND parent_id=?",
        (student_id, actor),
    ).fetchone()
    if not record:
        raise SchoolError("ACCESS_DENIED")
    return str(record[0])


def _fingerprint(body: NewAssignment) -> str:
    return sha256(body.model_dump_json().encode()).hexdigest()


def replay(db: Connection, actor: str, student_id: str, body: NewAssignment) -> Row | None:
    row = db.execute(
        "SELECT * FROM school_assignments WHERE parent_id=? AND request_id=?",
        (actor, body.request_id),
    ).fetchone()
    if row and (row["student_id"] != student_id or row["fingerprint"] != _fingerprint(body)):
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    return row


def insert(
    db: Connection, actor: str, student_id: str, body: NewAssignment, keys: list[RegionRef]
) -> Row:
    aid = database.new_id()
    db.execute(
        """INSERT INTO school_assignments
        (assignment_id,student_id,book_id,parent_id,relationship_id,request_id,fingerprint,status,
        version,scope_version,plan,scope,created_at)
        VALUES(?,?,?,?,?,?,?,'draft',1,0,?,?,?)""",
        (
            aid,
            student_id,
            body.book_id,
            actor,
            relationship(db, actor, student_id),
            body.request_id,
            _fingerprint(body),
            body.plan.model_dump_json(),
            _encode(keys),
            database.now().isoformat(),
        ),
    )
    return load(db, aid)


def update(db: Connection, row: Row, plan: AssignmentPlan, keys: list[RegionRef]) -> Row:
    changed = db.execute(
        """UPDATE school_assignments SET plan=?,scope=?,version=version+1
        WHERE assignment_id=? AND status='draft' AND version=?""",
        (plan.model_dump_json(), _encode(keys), row["assignment_id"], row["version"]),
    )
    if changed.rowcount != 1:
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    clear_reviews(db, row["assignment_id"])
    return load(db, row["assignment_id"])


def clear_reviews(db: Connection, assignment_id: str) -> None:
    db.execute("DELETE FROM school_assignment_previews WHERE assignment_id=?", (assignment_id,))


def begin_review(
    db: Connection, row: Row, actor: str, plan: AssignmentPlan, keys: list[RegionRef]
) -> str:
    preview_id = database.new_id()
    db.execute(
        """INSERT INTO school_assignment_previews VALUES(?,?,?,?,?,?,?,?)
        ON CONFLICT(assignment_id,parent_id) DO UPDATE SET preview_id=excluded.preview_id,
           relationship_id=excluded.relationship_id,version=excluded.version,scope=excluded.scope,
           plan=excluded.plan,created_at=excluded.created_at""",
        (
            preview_id,
            row["assignment_id"],
            actor,
            relationship(db, actor, row["student_id"]),
            row["version"],
            _encode(keys),
            plan.model_dump_json(),
            database.now().isoformat(),
        ),
    )
    return preview_id


def current_review(db: Connection, row: Row, actor: str, preview_id: str) -> Row:
    before = privacy.cutoff(db, row["student_id"])
    review = db.execute(
        """SELECT * FROM school_assignment_previews WHERE preview_id=?
       AND assignment_id=? AND parent_id=? AND version=? AND relationship_id=? AND created_at>?""",
        (
            preview_id,
            row["assignment_id"],
            actor,
            row["version"],
            relationship(db, actor, row["student_id"]),
            before.isoformat(),
        ),
    ).fetchone()
    if not review:
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    return review


def publish(db: Connection, row: Row, actor: str, preview: Row, plan: AssignmentPlan) -> Row:
    aid = row["assignment_id"]
    changed = db.execute(
        """UPDATE school_assignments SET status='published',plan=?,scope=?,
            publisher_id=?, relationship_id=?, version=version+1, scope_version=scope_version+1,
            published_at=coalesce(published_at,?), last_confirmation=?
            WHERE assignment_id=? AND version=?""",
        (
            plan.model_dump_json(),
            preview["scope"],
            actor,
            preview["relationship_id"],
            database.now().isoformat(),
            preview["preview_id"],
            aid,
            row["version"],
        ),
    )
    if changed.rowcount != 1:
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    if row["status"] == "draft":
        db.executemany(
            """INSERT INTO school_assignment_objectives(objective_id,assignment_id,goal,concept,target,recall_days)
            VALUES(?,?,?,?,?,?)""",
            [
                (database.new_id(), aid, goal.goal, goal.concept, plan.target, plan.recall_days)
                for goal in plan.goals
            ],
        )
    clear_reviews(db, aid)
    return load(db, aid)


def objectives(db: Connection, assignment_id: str) -> list[AssignmentObjective]:
    rows = db.execute(
        """SELECT objective_id,goal,concept,target,recall_days FROM school_assignment_objectives
        WHERE assignment_id=? ORDER BY rowid""",
        (assignment_id,),
    )
    return [AssignmentObjective.model_validate(dict(row)) for row in rows]
