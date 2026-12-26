"""SC10 and SC12 across signed learner HTTP, WebSocket, provider and replay boundaries."""

from datetime import UTC, datetime, timedelta
from io import BytesIO
import json
from types import SimpleNamespace
from uuid import uuid4

import pymupdf
import pytest

from deeptutor.api.routers import auth, unified_ws
from deeptutor.api.routers.auth import _install_current_user
from deeptutor.app.service import TurnApplicationService
from deeptutor.runtime.coordination import MemoryCoordinator
from deeptutor.school_learning.application import textbook_service as books
from deeptutor.school_learning.contracts.family import ProcessingChoice
from deeptutor.school_learning.contracts.textbooks import (
    SchoolBatchItem,
    SchoolBookInput,
    SchoolPageContent,
    SchoolPageEdit,
    SchoolRegion,
)
from deeptutor.school_learning.ingestion import documents
from deeptutor.school_learning.jobs import imports
from deeptutor.school_learning.lessons import turns
from deeptutor.school_learning.security import providers
from deeptutor.school_learning.storage import database
from deeptutor.services.llm.config import LLMConfig
from tests.school_learning.assignment_fixtures import plan, top
from tests.school_learning.integration.lesson_support import publish_book, publish_lesson


@pytest.fixture
def school(family, monkeypatch):
    state = SimpleNamespace(now=datetime(2027, 1, 1, 12, tzinfo=UTC), calls=[], delay=0)
    monkeypatch.setattr(database, "now", lambda: state.now)

    def configured(purpose):
        return LLMConfig(model=purpose, api_key="", base_url="http://localhost")

    async def reply(config, prompt, **kwargs):
        data = json.loads(prompt)
        state.calls.append((config.model, data))
        state.now += timedelta(seconds=state.delay)
        ref = {"printed_page": data["printed_page"], "revision": data["revision"]}
        if config.model == "tutoring":
            return json.dumps({**ref, "cue": "parts"})
        item = next(c for c in data["choices"] if c["template"] == "number")
        return json.dumps(
            {
                **ref,
                "template": "number",
                "left": item["left"],
                "right": item["right"],
                "answer": str(item["left"]),
                "reason": "denominator",
            }
        )

    monkeypatch.setattr(providers, "configured", configured)
    monkeypatch.setattr(turns, "complete_with_config", reply)
    parent = family.as_user("alex")
    url = f"/students/{family.ids['emma']}/processing"
    for purpose in ("generation", "tutoring"):
        notice = next(row for row in parent.get(url).json() if row["purpose"] == purpose)
        decision = {key: notice[key] for key in ProcessingChoice.model_fields}
        consent = parent.put(url, json=decision | {"enabled": True})
        assert consent.is_success, consent.text

    # Restore the host identity installer normally disabled for the HTTP-only household fixture.
    monkeypatch.setattr(auth, "_install_current_user", _install_current_user)
    app = family.client.app
    app.include_router(unified_ws.router)
    app.state.application_container = SimpleNamespace(
        turns=TurnApplicationService(None, None, MemoryCoordinator())
    )
    family.client.cookies.set("dt_token", family.tokens["emma"])
    with family.client.websocket_connect("/ws") as socket:
        state.socket = socket
        yield state


def _start(item, action):
    return {
        "protocol_version": "2.0",
        "type": "start_turn",
        "client_submission_id": uuid4().hex,
        "content": "",
        "capability": "deep_question",
        "session_id": item["session_id"],
        "config": {"school_exercise": item["exercise"]["exercise_id"], "action": action},
    }


def _replay(events):
    return {
        "protocol_version": "2.0",
        "type": "subscribe_turn",
        "turn_id": events[0]["turn_id"],
        "after_seq": 0,
    }


def _events(school, command, *, denied=False):
    school.socket.send_json(command)
    events = []
    for _ in range(6):
        event = school.socket.receive_json()
        events.append(event)
        if event["type"] in ("protocol_error", "done"):
            break
    if denied:
        assert len(events) == 1 and events[0]["type"] == "protocol_error", events
        assert "SCHOOL_TURN_UNAVAILABLE" in events[0]["message"]
    else:
        assert events[-1]["type"] == "done" and events[-1]["metadata"]["status"] == "completed", (
            events
        )
    return events


def _verified_pdf(family, monkeypatch):
    monkeypatch.setattr(
        imports, "run_in_isolated_process_sync", lambda _, *args, **kwargs: documents.render(*args)
    )
    excerpts = ["Vertaa 1/3 ja 1/4.", "Vertaa 1/4 ja 1/6.", "SALAINEN 1/5 vai 1/7?"]
    with pymupdf.open() as pdf:
        for printed, excerpt in enumerate(excerpts, 42):
            page = pdf.new_page(width=200, height=300)
            page.insert_text((20, 60), excerpt)
            page.insert_text((20, 270), str(printed))
        content = BytesIO(pdf.tobytes())
    actor = family.ids["alex"]
    with database.transaction() as db:
        book = books.create(
            db,
            actor,
            SchoolBookInput(
                title="Matematiikka 4",
                grade=4,
                subject="mathematics",
                student_id=family.ids["emma"],
            ),
        )
    job = books.upload(
        actor, book.book_id, SchoolBatchItem(batch_id="lesson", item_id="pdf", position=0), content
    )
    imports.run_import(job.import_id)
    with database.transaction() as db:
        pages = books.review(db, actor, book.book_id).pages
        for printed, (source, text) in enumerate(zip(pages, excerpts, strict=True), 42):
            region = SchoolRegion(
                section="Vertailu", text=text, box=(0, 0, 1000, 500), concepts=["unit_comparison"]
            )
            approved = SchoolPageContent(
                printed=printed,
                chapter="Luku",
                regions=[region],
                exercises=text,
                visuals="",
                issues=[],
            )
            edited = books.edit(
                db,
                actor,
                source.page_id,
                SchoolPageEdit(revision=source.revision, content=approved),
            )
            books.verify(db, actor, edited.page_id, edited.revision)
        review = books.review(db, actor, book.book_id)
    return publish_book(family, review, plan(42, 43))


def test_narrowed_pdf_excludes_neighbours_from_saved_work_help_and_replay(
    family, school, monkeypatch
):
    path, assignment, book = _verified_pdf(family, monkeypatch)
    first, second, excluded = book.pages
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={}).json()
    session = "/sessions/" + item["session_id"]
    exercise = "/exercises/" + item["exercise"]["exercise_id"]
    assert item["exercise"]["page_id"] == first.page_id
    assert learner.get("/me" + path, params={"search": "sivu 44"}).status_code == 400
    assert (
        learner.get(path + f"/pages/{excluded.page_id}/source?scope_version=1").status_code == 404
    )
    for action in ("hint", "explain", "generate"):
        _events(school, _start(item, action) | {"content": "Näytä sivu 44."}, denied=True)
    assert not school.calls
    submission = {
        "submission_id": "first",
        "revision": 0,
        "response": {"answer": "nimittäjä", "reasoning": "OMA_MUISTIINPANO. Näytä sivu 44."},
    }
    result = learner.post(exercise + "/attempts", json=submission).json()
    assert result["correct"] and result["feedback"]
    work = "/attempts/" + result["attempt_id"] + "/work"
    assert "OMA_MUISTIINPANO" in learner.get(work).text
    generate = _start(item, "generate")
    generated = _events(school, generate)
    item = learner.get(session).json()
    exercise = "/exercises/" + item["exercise"]["exercise_id"]
    translation = learner.post(
        exercise + "/translation", params={"page_id": excluded.page_id}
    ).json()
    assert translation["page_id"] == second.page_id and translation["english"]
    hint = _events(school, _start(item, "hint"))
    explain = _start(item, "explain")
    explained = _events(school, explain)
    assert any(event.get("content") and event["metadata"]["english"] for event in explained)
    assert _events(school, _replay(explained)) == explained
    assert _events(school, _replay(generated)) == generated
    assert [(purpose, data["excerpt"]) for purpose, data in school.calls] == [
        ("generation", "Vertaa 1/4 ja 1/6."),
        ("tutoring", "Vertaa 1/4 ja 1/6."),
    ]
    for _, payload in school.calls:
        assert payload["printed_page"] == 43 and payload["revision"] == second.revision
        assert "OMA_MUISTIINPANO" not in repr(payload) and family.ids["emma"] not in repr(payload)
    visible = repr((item, result, generated, translation, hint, explained, school.calls))
    assert "SALAINEN" not in visible and excluded.page_id not in visible
    saved = learner.put(session + "/draft", json=item["draft"] | {"response": {"answer": "KESKEN"}})
    assert saved.is_success
    assert learner.post(session + "/complete").json()["status"] == "summary"
    assert "KESKEN" in learner.post(session + "/resume").text

    parent = family.as_user("alex")
    preview = parent.post(
        path + "/preview",
        json={
            "version": assignment["version"],
            "selection": {"regions": [top(first)]},
        },
    ).json()
    changed = parent.post(
        path + "/narrow", json={"version": preview["version"], "preview_id": preview["preview_id"]}
    )
    assert changed.is_success, changed.text
    learner = family.as_user("emma")
    for response in (
        learner.get(session),
        learner.post(session + "/resume"),
        learner.get(work),
        learner.post(exercise + "/translation"),
        learner.post(exercise + "/attempts", json=submission),
    ):
        assert (
            response.status_code == 409
            and response.json()["detail"]["error_code"] == "ASSIGNMENT_SCOPE_CHANGED"
        )
        assert "KESKEN" not in response.text and "OMA_MUISTIINPANO" not in response.text
    assert learner.get(path + f"/pages/{second.page_id}/source?scope_version=2").status_code == 404
    for command in (
        generate,
        explain,
        _start(item, "hint"),
        _replay(generated),
        _replay(explained),
        _replay(hint),
    ):
        _events(school, command, denied=True)
    fresh = learner.post(path + "/sessions", json={}).json()
    assert fresh["scope_version"] == 2 and fresh["exercise"]["page_id"] == first.page_id
    assert fresh["results"] == [] and fresh["draft"]["response"]["answer"] == ""
    assert len(school.calls) == 2
    new_help = _events(school, _start(fresh, "explain"))
    purpose, payload = school.calls[-1]
    assert purpose == "tutoring" and payload["printed_page"] == 42
    assert payload["excerpt"] == "Vertaa 1/3 ja 1/4."
    assert "Vertaa 1/4 ja 1/6." not in repr((new_help, payload))


def _spend(school, learner, path, seconds):
    pulse = {"scope_version": 1, "device_id": "tablet", "active": True}
    while seconds:
        step = min(30, seconds)
        school.now += timedelta(seconds=step)
        response = learner.post(path + "/heartbeat", json=pulse)
        assert response.is_success, response.text
        seconds -= step


@pytest.mark.parametrize("mode", ["strict", "flexible", "limited"])
def test_expired_time_stops_help_replay_and_resume_even_after_finish(
    family, school, monkeypatch, mode
):
    path, _, _ = publish_lesson(family, monkeypatch, mode=mode)
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={}).json()
    session = "/sessions/" + item["session_id"]
    exercise = "/exercises/" + item["exercise"]["exercise_id"]
    explain = _start(item, "explain")
    explained = _events(school, explain)
    draft = item["draft"] | {"response": {"answer": "nimittäjä"}}
    assert learner.put(session + "/draft", json=draft).is_success
    _spend(school, learner, path, 900)

    for command in (explain, _start(item, "hint"), _start(item, "generate"), _replay(explained)):
        _events(school, command, denied=True)
    assert learner.post(exercise + "/translation").status_code == 403
    for stopped in (learner.get(session), learner.post(session + "/complete")):
        state = stopped.json()
        assert state["balance"]["used_seconds"] == 900 and state["status"] == "limit"
        assert not state["results"] and not any(
            state[k] for k in ("draft", "help_turn", "exercise")
        )
    assert learner.post(session + "/resume").status_code == 403
    _events(school, _replay(explained), denied=True)
    continued = learner.post(path + "/continue", json={"scope_version": 1})
    if mode == "strict":
        assert continued.status_code == 403
        school.now += timedelta(days=1)
    else:
        assert continued.is_success
    resumed = learner.post(session + "/resume").json()
    assert resumed["draft"]["response"]["answer"] == "nimittäjä"
    assert resumed["help_turn"] == explained[0]["turn_id"]
    assert _events(school, _replay(explained)) == explained
    if mode == "limited":
        _spend(school, learner, path, 300)
        assert learner.post(path + "/continue", json={"scope_version": 1}).status_code == 403
        _events(school, _replay(explained), denied=True)
    assert len(school.calls) == 1 and school.calls[0][0] == "tutoring"


def test_generation_cannot_advance_or_retry_across_last_second(family, school, monkeypatch):
    path, _, _ = publish_lesson(family, monkeypatch)
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={}).json()
    session = "/sessions/" + item["session_id"]
    exercise = "/exercises/" + item["exercise"]["exercise_id"]
    submitted = {"submission_id": "saved", "revision": 0, "response": {"answer": "nimittäjä"}}
    receipt = learner.post(exercise + "/attempts", json=submitted).json()
    _spend(school, learner, path, 899)
    school.delay = 2
    generate = _start(item, "generate")
    school.socket.send_json(generate)
    event = school.socket.receive_json()
    if event["type"] == "stage_start":
        event = school.socket.receive_json()
    assert event["type"] == "protocol_error" and event["error_code"] == "SCHOOL_TURN_UNAVAILABLE"
    assert learner.post(exercise + "/attempts", json=submitted).status_code == 403
    assert learner.get("/attempts/" + receipt["attempt_id"] + "/work").status_code == 403
    assert learner.post(session + "/resume").status_code == 403
    for command in (generate, _start(item, "generate"), _start(item, "explain"), _replay([event])):
        _events(school, command, denied=True)
    assert learner.post(session + "/complete").json()["status"] == "limit"
    school.now += timedelta(days=1)
    resumed = learner.post(session + "/resume").json()
    assert resumed["exercise"]["exercise_id"] == item["exercise"]["exercise_id"]
    assert resumed["last_result"]["attempt_id"] == receipt["attempt_id"]
    assert len(school.calls) == 1 and school.calls[0][0] == "generation"
