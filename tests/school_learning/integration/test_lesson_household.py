"""Authenticated household integration across family, verified scope, daily ledger and exercises."""

from datetime import UTC, datetime, timedelta

import pytest

from deeptutor.school_learning.storage import database
from tests.school_learning.integration.lesson_support import publish_lesson


def test_private_session_bound_to_verified_regions_and_current_assignment(family, monkeypatch):
    from tests.school_learning.assignment_fixtures import top

    monkeypatch.setattr(database, "now", lambda: datetime(2027, 1, 1, 12, tzinfo=UTC))
    path, assignment, book = publish_lesson(family, monkeypatch)
    learner = family.as_user("emma")
    statuses = learner.get(path + "/sessions").json()
    assert len(statuses) == 1 and statuses[0]["status"] == "new"
    begin = learner.post(path + "/sessions", json={"objective_id": statuses[0]["objective_id"]})
    assert begin.is_success, begin.text
    current = begin.json()
    assert "Salainen" not in begin.text
    assert current["exercise"]["printed_page"] == 42
    session = "/sessions/" + current["session_id"]
    exercise = current["exercise"]["exercise_id"]
    url = "/exercises/" + exercise
    forbidden = session + "/exercise"
    assert family.as_user("lee").get(forbidden).status_code == 404
    assert family.as_user("alex").get(forbidden).status_code == 403
    learner = family.as_user("emma")
    assert learner.post(url + "/translation").json()["translated"]
    submission = {"submission_id": "item-1", "revision": 0, "response": {"answer": "nimittäjä"}}
    outcome = learner.post(url + "/attempts", json=submission)
    assert outcome.is_success, outcome.text
    assert outcome.json()["correct"] and not outcome.json()["assisted"]
    assert outcome.json()["translated"]
    assert (
        learner.post(url + "/attempts", json=submission).json()["attempt_id"]
        == outcome.json()["attempt_id"]
    )
    next_step = learner.post(session + "/advance", json={"exercise_id": exercise})
    assert next_step.is_success, next_step.text
    assert next_step.json()["exercise"]["printed_page"] == 43
    user = family.as_user("alex")
    allowed = {"regions": [top(book.pages[0])]}
    preview = user.post(
        path + "/preview", json={"version": assignment["version"], "selection": allowed}
    ).json()
    changed = user.post(
        path + "/narrow", json={"version": preview["version"], "preview_id": preview["preview_id"]}
    )
    assert changed.is_success, changed.text
    learner = family.as_user("emma")
    assert learner.get(session).status_code == 409
    assert learner.get("/attempts/" + outcome.json()["attempt_id"] + "/work").status_code == 409
    assert learner.post(url + "/attempts", json=submission).status_code == 409


@pytest.mark.parametrize("mode", ["strict", "flexible", "limited"])
def test_daily_limit_prevents_answer_and_preserves_saved_draft(family, monkeypatch, mode):
    now = [datetime(2027, 1, 1, 12, tzinfo=UTC)]
    monkeypatch.setattr(database, "now", lambda: now[0])
    path, _, _ = publish_lesson(family, monkeypatch, mode=mode)
    learner = family.as_user("emma")
    current = learner.post(path + "/sessions", json={}).json()
    session = "/sessions/" + current["session_id"]
    exercise = current["exercise"]["exercise_id"]
    draft = {"exercise_id": exercise, "revision": 0, "response": {"answer": "osoittaja"}}
    assert learner.put(session + "/draft", json=draft).is_success
    heartbeat = {"scope_version": 1, "device_id": "tablet", "active": True}
    for _ in range(30):
        now[0] += timedelta(seconds=30)
        clock = learner.post(path + "/heartbeat", json=heartbeat)
        assert clock.is_success, clock.text
    stopped = learner.get(session).json()
    assert stopped["status"] == "limit" and stopped["draft"] is None
    submission = {"submission_id": "blocked", "revision": 1, "response": {"answer": "nimittäjä"}}
    assert learner.post("/exercises/" + exercise + "/attempts", json=submission).status_code == 403
    assert learner.post(session + "/resume").status_code == 403
    if mode == "strict":
        assert not stopped["balance"]["can_continue"]
        assert learner.post(path + "/continue", json={"scope_version": 1}).status_code == 403
        now[0] += timedelta(days=1)
    else:
        assert stopped["balance"]["can_continue"]
        assert learner.post(path + "/continue", json={"scope_version": 1}).is_success
    resumed = learner.post(session + "/resume").json()
    assert resumed["draft"]["response"]["answer"] == "osoittaja"
    assert resumed["completed"] == 0 and resumed["exercise"]["exercise_id"] == exercise


def test_finish_does_not_charge_inactive_learner(family, monkeypatch):
    now = [datetime(2027, 1, 1, 12, tzinfo=UTC)]
    monkeypatch.setattr(database, "now", lambda: now[0])
    path, _, _ = publish_lesson(family, monkeypatch)
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={}).json()
    session = "/sessions/" + item["session_id"]
    now[0] += timedelta(seconds=5)
    ended = learner.post(session + "/complete").json()
    now[0] += timedelta(seconds=30)
    assert (
        learner.get(session).json()["balance"]["used_seconds"]
        == ended["balance"]["used_seconds"]
        == 5
    )


def test_pdf_fifth_locator_is_displayed_as_printed_page_42(family, monkeypatch):
    from io import BytesIO

    from PIL import Image
    import pymupdf

    from deeptutor.school_learning.application import textbook_service as books
    from deeptutor.school_learning.contracts.textbooks import (
        SchoolBatchItem,
        SchoolBookInput,
        SchoolPageContent,
        SchoolPageEdit,
        SchoolRegion,
    )
    from deeptutor.school_learning.ingestion import documents
    from deeptutor.school_learning.jobs import imports
    from tests.school_learning.assignment_fixtures import plan, top
    from tests.school_learning.integration.lesson_support import publish_book

    monkeypatch.setattr(database, "now", lambda: datetime(2027, 1, 1, 12, tzinfo=UTC))
    monkeypatch.setattr(
        imports, "run_in_isolated_process_sync", lambda _, *args, **kwargs: documents.render(*args)
    )
    with pymupdf.open() as pdf:
        for i in range(4):
            pdf.new_page(width=200, height=300).insert_text((20, 30), f"Excluded {i}")
        fifth = pdf.new_page(width=200, height=300)
        fifth.draw_rect((0, 0, 200, 150), fill=(1, 0, 0))
        fifth.draw_rect((0, 150, 200, 300), fill=(0, 0, 1))
        fifth.insert_text((20, 60), "Vertaile 1/3 ja 1/4")
        fifth.insert_text((20, 270), "42")
        content = BytesIO(pdf.tobytes())
    parent = family.ids["alex"]
    with database.transaction() as db:
        book = books.create(
            db,
            parent,
            SchoolBookInput(
                title="Matematiikka 4",
                grade=4,
                subject="mathematics",
                student_id=family.ids["emma"],
            ),
        )
    job = books.upload(
        parent, book.book_id, SchoolBatchItem(batch_id="lesson", item_id="pdf", position=0), content
    )
    imports.run_import(job.import_id)
    with database.transaction() as db:
        page = books.review(db, parent, book.book_id).pages[4]
        assert page.locator == 5
        approved = SchoolPageContent(
            printed=42,
            chapter="Luku",
            regions=[
                SchoolRegion(
                    section="Vertailu",
                    text="Vertaile 1/3 ja 1/4",
                    box=(0, 0, 1000, 500),
                    concepts=["unit_comparison"],
                )
            ],
            exercises="Vertaile",
            visuals="",
            issues=[],
        )
        updated = books.edit(
            db, parent, page.page_id, SchoolPageEdit(revision=page.revision, content=approved)
        )
        books.verify(db, parent, updated.page_id, updated.revision)
        review = books.review(db, parent, book.book_id)
    config = plan() | {"selection": {"regions": [top(review.pages[4])]}}
    path, _, _ = publish_book(family, review, config)
    learner = family.as_user("emma")
    task = learner.post(path + "/sessions", json={}).json()["exercise"]
    assert task["page_id"] == page.page_id and task["printed_page"] == 42
    source = learner.get(path + f"/pages/{page.page_id}/source?scope_version=1")
    assert source.headers["X-School-Printed"] == "42"
    with Image.open(BytesIO(source.content)) as crop:
        assert crop.getpixel((20, 20)) == (255, 0, 0)
        assert (0, 0, 255) not in set(crop.getdata())
    assert (
        learner.get(path + f"/pages/{review.pages[3].page_id}/source?scope_version=1").status_code
        == 404
    )


def test_reading_work_and_retrying_old_acks_after_finish_never_restart_the_clock(
    family, monkeypatch
):
    now = [datetime(2027, 1, 1, 12, tzinfo=UTC)]
    monkeypatch.setattr(database, "now", lambda: now[0])
    path, _, _ = publish_lesson(family, monkeypatch)
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={}).json()
    session = "/sessions/" + item["session_id"]
    exercise = item["exercise"]["exercise_id"]
    url = f"/exercises/{exercise}/attempts"
    submission = {"submission_id": "first", "revision": 0, "response": {"answer": "nimittäjä"}}
    answer = learner.post(url, json=submission).json()
    now[0] += timedelta(seconds=5)
    ended = learner.post(session + "/complete").json()
    assert ended["balance"]["used_seconds"] == 5
    now[0] += timedelta(seconds=30)
    assert learner.get("/attempts/" + answer["attempt_id"] + "/work").is_success
    assert learner.post(url, json=submission).json()["attempt_id"] == answer["attempt_id"]
    now[0] += timedelta(seconds=60)
    assert learner.get(session).json()["balance"]["used_seconds"] == 5


def test_real_lesson_recovers_through_fresh_simpler_and_original_work(family, monkeypatch):
    """Signed school commands, verified crop, real turn service and the actual lesson store."""
    import asyncio
    from uuid import uuid4

    from deeptutor.app.service import TurnApplicationService, school_identity
    from deeptutor.modules import catalog
    from deeptutor.runtime.coordination import MemoryCoordinator
    from deeptutor.school_learning.application import lessons

    now = [datetime(2027, 1, 1, 12, tzinfo=UTC)]
    monkeypatch.setattr(database, "now", lambda: now[0])
    path, _, _ = publish_lesson(family, monkeypatch)
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={}).json()
    session = "/sessions/" + item["session_id"]
    student = family.ids["emma"]

    def key():
        with database.transaction(write=False) as db:
            return lessons.activity(
                db, student, item["exercise"]["exercise_id"], active=False
            ).problem

    def send(text, reason="", correcting=None):
        data = {
            "submission_id": uuid4().hex,
            "revision": item["draft"]["revision"],
            "correction_of": correcting,
            "response": {"answer": text, "reasoning": reason},
        }
        url = "/exercises/" + item["exercise"]["exercise_id"] + "/attempts"
        response = learner.post(url, json=data)
        assert response.is_success, response.text
        result = response.json()
        again = learner.post(url, json=data)
        assert again.is_success and again.json()["attempt_id"] == result["attempt_id"]
        assert again.json()["events"] == []
        return result

    def advance():
        next_item = learner.post(
            session + "/advance", json={"exercise_id": item["exercise"]["exercise_id"]}
        )
        assert next_item.is_success, next_item.text
        next_view = next_item.json()
        assert next_view["objective_id"] == item["objective_id"]
        assert next_view["exercise"]["exercise_id"] != item["exercise"]["exercise_id"]
        assert not next_view["help_turn"] and not next_view["last_result"]
        assert next_view == learner.get(session).json()
        return next_view

    async def hint():
        service = TurnApplicationService(None, None, MemoryCoordinator())
        token = school_identity.set(lambda: student)
        try:
            _, turn = await service.start_turn(
                {
                    "content": "",
                    "capability": "deep_question",
                    "session_id": item["session_id"],
                    "config": {
                        "school_exercise": item["exercise"]["exercise_id"],
                        "action": "hint",
                    },
                    "client_submission_id": uuid4().hex,
                }
            )
            events = [event async for event in service.subscribe_turn(turn["id"])]
            assert events[-1]["metadata"]["status"] == "completed"
            assert "Vertaa yhtä palaa" in events[1]["content"]
        finally:
            school_identity.reset(token)

    monkeypatch.setattr(catalog, "module_enabled", lambda *a: True)
    reason = "Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät."
    for _ in range(2):
        assert send(key().key)["correct"]
        item = advance()
    assert item["exercise"]["printed_page"] == 42
    first = send("¼", "Neljä on suurempi kuin kolme.")
    assert first["correct"] is False and first["reasoning"] is False
    item = learner.get(session).json()
    asyncio.run(hint())
    revised = send("⅓", reason, first["attempt_id"])
    assert revised["assisted"] and revised["next_step"] == "fresh"
    assert revised["correction_of"] == first["attempt_id"]
    item = advance()
    pair = key()
    assert not item["exercise"]["simpler"] and pair.problem_id != "unit_comparison-pieces-3-4"
    assert send(f"1/{max(pair.left, pair.right)}")["next_step"] == "simpler"
    item = advance()
    assert item["exercise"]["simpler"]
    asyncio.run(hint())
    supported = send(key().key)
    assert supported["next_step"] == "simpler" and supported["assisted"]
    item = advance()
    assert item["exercise"]["simpler"]
    assert learner.post("/exercises/" + item["exercise"]["exercise_id"] + "/translation").is_success
    recovered = send(key().key)
    assert (
        not recovered["assisted"] and recovered["translated"] and recovered["next_step"] == "return"
    )
    item = advance()
    assert not item["exercise"]["simpler"]
    assert item["completed"] == 6
    with database.transaction(write=False) as db:
        records = db.execute("SELECT outcome FROM school_lesson_attempts").fetchall()
        assert len(records) == 7
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
