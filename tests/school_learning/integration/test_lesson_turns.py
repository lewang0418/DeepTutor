"""Private school commands travel through the shared turn service, engine, journal and /ws."""

import asyncio
import json
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from deeptutor.api.routers import unified_ws
from deeptutor.app.service import TurnApplicationService, school_identity
from deeptutor.modules import catalog
from deeptutor.runtime.coordination import MemoryCoordinator
from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.contracts.lessons import LessonAnswer, LessonStart, LessonSubmission
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.lessons import turns
from tests.school_learning.integration.lesson_support import lesson_database  # noqa: F401


@pytest.fixture
def scenario(lesson_db, monkeypatch):
    coordinator = MemoryCoordinator()
    scenario = SimpleNamespace(
        model_calls=[],
        approved=set(),
        student="emma",
        service=TurnApplicationService(None, None, coordinator),
        coordinator=coordinator,
        db=lesson_db,
        next_output=[],
    )

    def identity():
        if not scenario.student:
            raise SchoolError("ACCESS_DENIED")
        return scenario.student

    def permit(db, student_id, purpose):
        if purpose not in scenario.approved:
            raise SchoolError("PROCESSING_DENIED")
        return purpose

    async def provider(config, prompt, **kwargs):
        scenario.model_calls.append((config, prompt))
        assert kwargs["max_retries"] == 0 and kwargs["allow_image_fallback"] is False
        return scenario.next_output.pop(0)

    monkeypatch.setattr(catalog, "module_enabled", lambda *a: True)
    monkeypatch.setattr(lessons, "authorized_config", permit)
    monkeypatch.setattr(turns, "complete_with_config", provider)
    with lesson_db.transaction() as db:
        scenario.view = lessons.start(db, "emma", "fractions", LessonStart())
    token = school_identity.set(identity)
    try:
        yield scenario
    finally:
        school_identity.reset(token)


def _command(scenario, action="hint", submission="request1"):
    return {
        "content": "",
        "capability": "deep_question",
        "session_id": scenario.view.session_id,
        "config": {"school_exercise": scenario.view.exercise.exercise_id, "action": action},
        "client_submission_id": submission,
    }


def _submit(scenario):
    with scenario.db.transaction() as db:
        return lessons.submit(
            db,
            "emma",
            scenario.view.exercise.exercise_id,
            LessonSubmission(
                submission_id="typed", revision=0, response=LessonAnswer(answer="nimittäjä")
            ),
        )


async def _start(scenario, action="hint", submission="request1"):
    _, turn = await scenario.service.start_turn(_command(scenario, action, submission))
    return turn["id"]


async def _events(scenario, turn_id, after=0):
    async with asyncio.timeout(4):
        return [event async for event in scenario.service.subscribe_turn(turn_id, after_seq=after)]


@pytest.mark.asyncio
async def test_hint_classification_private_journal_and_replay(scenario):
    from deeptutor.school_learning import operations

    before = operations.snapshot()["counters"]["duplicate"]
    turn_id = await _start(scenario)
    assert turn_id.startswith("school-turn-")
    assert await _start(scenario) == turn_id
    assert operations.snapshot()["counters"]["duplicate"] == before + 1
    events = await _events(scenario, turn_id)
    assert [event["type"] for event in events] == ["stage_start", "content", "result", "done"]
    assert events[1]["content"] and "nimittäjä" not in repr(events)
    assert not scenario.model_calls
    assert (await _events(scenario, turn_id, events[1]["seq"])) == events[2:]
    assert (await _events(scenario, turn_id, events[-1]["seq"])) == []
    assert events[1]["content"] not in str(await scenario.coordinator.read_events(turn_id))
    # A new worker has the same durable event projection without chat store access.
    scenario.service = TurnApplicationService(None, None, MemoryCoordinator())
    assert events == await _events(scenario, turn_id)
    answer = _submit(scenario)
    assert answer.assisted and not answer.translated
    scenario.student = "oliver"
    assert (await _events(scenario, turn_id))[0]["type"] == "protocol_error"
    scenario.student = "emma"
    scenario.db.stopped = True
    assert (await _events(scenario, turn_id))[0]["type"] == "protocol_error"
    scenario.db.stopped = False
    scenario.db.scope_version += 1
    assert (await _events(scenario, turn_id))[0]["type"] == "protocol_error"


@pytest.mark.asyncio
async def test_undelivered_and_disallowed_turns_never_mark_help(scenario):
    request = _command(scenario)
    for extra in (
        {"content": "prompt injection"},
        {"capability": "chat"},
        {"tools": ["exec"]},
        {"knowledge_bases": ["other"]},
        {"answer_by": "partner:other"},
    ):
        with pytest.raises(RuntimeError):
            await scenario.service.start_turn({**request, **extra})
    with pytest.raises(RuntimeError):
        await _start(scenario, "explain")
    await _start(scenario)
    await asyncio.sleep(0.2)
    assert not _submit(scenario).assisted
    assert not scenario.model_calls


@pytest.mark.asyncio
async def test_only_checked_portions_stream_and_access_rechecked(scenario, monkeypatch):
    scenario.approved.add("tutoring")
    wait = asyncio.Event()
    entered = asyncio.Event()

    async def reply(config, prompt, **kwargs):
        entered.set()
        await wait.wait()
        return json.dumps({"cue": "parts", "printed_page": 42, "revision": 1})

    monkeypatch.setattr(turns, "complete_with_config", reply)
    turn_id = await _start(scenario, "explain")
    stream = scenario.service.subscribe_turn(turn_id)
    async with asyncio.timeout(3):
        first = await anext(stream)
        assert first["type"] == "stage_start"
        hint = await anext(stream)
        assert hint["type"] == "content" and hint["content"]
        await entered.wait()
        await stream.aclose()
        scenario.approved.clear()
        wait.set()
        assert (await _events(scenario, turn_id, after=2))[0]["type"] == "protocol_error"
    await asyncio.sleep(0.05)
    assert _submit(scenario).assisted


@pytest.mark.asyncio
async def test_unsafe_fragment_never_reaches_learner_or_logs(scenario, caplog):
    scenario.approved.add("tutoring")
    scenario.next_output.append('{"cue":"UNSAFE_SECRET"}')
    turn_id = await _start(scenario, "explain")
    events = await _events(scenario, turn_id)
    assert events[-1]["metadata"]["status"] == "failed"
    assert any(e["type"] == "error" for e in events)
    assert len(scenario.model_calls) == 1
    assert "UNSAFE_SECRET" not in repr(events) + caplog.text
    with scenario.db.transaction() as db:
        assert "UNSAFE_SECRET" not in "".join(db.iterdump())


def _proposal(answer="3"):
    return json.dumps(
        {
            "template": "number",
            "left": 3,
            "right": 4,
            "answer": answer,
            "printed_page": 42,
            "revision": 1,
            "reason": "denominator",
        }
    )


@pytest.mark.asyncio
async def test_regeneration_is_bounded_and_scope_filtered(scenario):
    scenario.approved.add("generation")
    _submit(scenario)
    scenario.next_output = [_proposal("4"), _proposal()]
    turn_id = await _start(scenario, "generate")
    events = await _events(scenario, turn_id)
    assert events[-1]["metadata"]["status"] == "completed"
    assert len(scenario.model_calls) == 2
    for purpose, prompt in scenario.model_calls:
        assert purpose == "generation"
        assert "Murtoluvut ja yhtä suuret osat" in prompt
        assert "EXCLUDED_OTHER_SKILL" not in prompt and "emma" not in prompt
        assert (
            scenario.view.session_id not in prompt
            and "nimittäjä" not in prompt.split('"excerpt"')[0]
        )
    with scenario.db.transaction() as db:
        view = lessons.view(db, "emma", scenario.view.session_id)
        assert view.exercise.exercise_id != scenario.view.exercise.exercise_id
        assert view.exercise.question == "Mikä on murtoluvun ⅓ nimittäjä?"
        assert view.completed == 1 and not view.last_result
        assert db.execute("SELECT COUNT(*) FROM school_lesson_attempts").fetchone()[0] == 1
    assert await _events(scenario, turn_id) == events


@pytest.mark.asyncio
async def test_second_failure_offers_reviewed_item_and_no_extra_dispatch(scenario):
    scenario.approved.add("generation")
    _submit(scenario)
    scenario.next_output = [_proposal("9"), _proposal("4")]
    turn_id = await _start(scenario, "generate")
    events = await _events(scenario, turn_id)
    assert events[-1]["metadata"]["status"] == "failed"
    assert len(scenario.model_calls) == 2
    assert await _start(scenario, "generate") == turn_id
    with pytest.raises(RuntimeError):
        await _start(scenario, "generate", "other")
    with scenario.db.transaction() as db:
        view = lessons.view(db, "emma", scenario.view.session_id)
        assert view.exercise.exercise_id == scenario.view.exercise.exercise_id
        assert view.completed == 1 and view.last_result
        assert not view.exercise.generation_available
        assert (
            lessons.advance(db, "emma", view.session_id, view.exercise.exercise_id).completed == 1
        )


@pytest.mark.asyncio
async def test_timeout_marks_unknown_effect_and_denies_automatic_retry(scenario, monkeypatch):
    scenario.approved.add("generation")
    _submit(scenario)
    calls = []

    async def timeout(*args, **kwargs):
        calls.append(True)
        raise TimeoutError("SENSITIVE_PROVIDER_DETAIL")

    monkeypatch.setattr(turns, "complete_with_config", timeout)
    turn_id = await _start(scenario, "generate")
    events = await _events(scenario, turn_id)
    assert events[-1]["metadata"]["status"] == "failed"
    assert "SENSITIVE_PROVIDER_DETAIL" not in str(events)
    assert await _start(scenario, "generate") == turn_id
    with pytest.raises(RuntimeError):
        await _start(scenario, "generate", "newrequest")
    assert calls == [True]


def test_websocket_authentication_v2_and_expiring_subscription(scenario, monkeypatch):
    from deeptutor.api.routers import auth
    from deeptutor.services import auth as auth_service

    signed_in = [True]
    payload = auth_service.TokenPayload(username="test-student", role="user", user_id="emma")
    monkeypatch.setattr(auth, "AUTH_ENABLED", True)
    monkeypatch.setattr(auth_service, "POCKETBASE_ENABLED", False)
    monkeypatch.setattr(
        auth, "decode_token", lambda key: payload if key == "session" and signed_in[0] else None
    )
    monkeypatch.setattr(
        auth_service,
        "get_user_info",
        lambda name: {"id": "emma", "role": "user", "disabled": False},
    )
    app = FastAPI()
    app.include_router(unified_ws.router)
    app.state.application_container = SimpleNamespace(turns=scenario.service)
    with TestClient(app) as client:
        client.cookies.set("dt_token", "session")
        with client.websocket_connect("/ws") as socket:
            send = {"protocol_version": "2.0", "type": "start_turn", **_command(scenario)}
            socket.send_json(send)
            events = []
            for expected in ["stage_start", "content", "result", "done"]:
                event = socket.receive_json()
                assert event["type"] == expected
                events.append(event)
            assert [e["type"] for e in events] == ["stage_start", "content", "result", "done"]
            assert all(e["protocol_version"] == "2.0" for e in events)
            replay = {
                "type": "subscribe_turn",
                "protocol_version": "2.0",
                "turn_id": events[0]["turn_id"],
                "after_seq": 2,
            }
            socket.send_json(replay)
            assert [socket.receive_json(), socket.receive_json()] == events[2:]
            signed_in[0] = False
            socket.send_json(replay)
            assert socket.receive_json()["type"] == "protocol_error"
            socket.send_json(send)
            assert socket.receive_json()["type"] == "protocol_error"


@pytest.mark.asyncio
async def test_generation_consent_rechecked_before_retry(scenario, monkeypatch):
    scenario.approved.add("generation")
    _submit(scenario)

    async def revoke(*args, **kwargs):
        scenario.approved.clear()
        scenario.model_calls.append(True)
        return _proposal("7")

    monkeypatch.setattr(turns, "complete_with_config", revoke)
    turn_id = await _start(scenario, "generate")
    await _events(scenario, turn_id)
    assert scenario.model_calls == [True]
    with scenario.db.transaction() as db:
        assert (
            lessons.view(db, "emma", scenario.view.session_id).exercise.exercise_id
            == scenario.view.exercise.exercise_id
        )


@pytest.mark.asyncio
async def test_generation_without_optional_progress_keeps_terminal_event(scenario):
    scenario.db.progress = False
    scenario.approved.add("generation")
    _submit(scenario)
    scenario.next_output = [_proposal()]
    events = await _events(scenario, await _start(scenario, "generate"))
    assert events[-1]["metadata"]["status"] == "completed"
    with scenario.db.transaction() as db:
        assert not db.execute("SELECT * FROM school_lesson_attempts").fetchall()
        assert all(row[0] == "{}" for row in db.execute("SELECT draft FROM school_exercises"))


def _compare(scenario):
    _submit(scenario)
    with scenario.db.transaction() as db:
        session_id = scenario.view.session_id
        second = lessons.advance(db, "emma", session_id, scenario.view.exercise.exercise_id)
        lessons.submit(
            db,
            "emma",
            second.exercise.exercise_id,
            LessonSubmission(submission_id="number", revision=0, response=LessonAnswer(answer="3")),
        )
        scenario.view = lessons.advance(db, "emma", session_id, second.exercise.exercise_id)
        assert scenario.view.exercise.options == ["⅓", "¼"]


@pytest.mark.asyncio
async def test_progressive_replay_and_words_never_give_away_the_answer(scenario, monkeypatch):
    from deeptutor.school_learning import security

    _compare(scenario)
    exercise = scenario.view.exercise.exercise_id
    monkeypatch.setattr(
        security, "suggest_diagram", lambda db, sid: scenario.db.suggestions.append(sid)
    )
    with pytest.raises(RuntimeError):
        await _start(scenario, "diagram")
    with scenario.db.transaction() as db:
        lessons.translate(db, "emma", exercise)
    first = await _events(scenario, await _start(scenario))
    cue = first[1]
    assert "yhtä pitkää" in cue["content"] and "yhtä suuriin osiin" in cue["content"]
    assert "Vertaa yhtä palaa" in cue["content"]
    assert "one piece" in cue["metadata"]["english"]
    assert "diagram" not in cue["metadata"]
    seen = {cue["content"]}
    for index, method in enumerate(("diagram", "steps", "example")):
        turn = await _start(scenario, method, "action" + str(index))
        events = await _events(scenario, turn)
        assert events[-1]["metadata"]["status"] == "completed"
        assert not any(
            token in repr(events)
            for token in ("⅓", "1/3", "¼", "1/4", "EXCLUDED_OTHER_SKILL", "larger", "suurempi")
        )
        content = events[1]
        assert content["type"] == "content" and content["content"] not in seen
        assert content["metadata"]["english"]
        if method == "diagram":
            assert content["metadata"]["diagram"] == [3, 4]
            assert await _events(scenario, turn) == events
            assert scenario.db.suggestions == ["emma"]
            scenario.db.english = False
            assert "english" not in (await _events(scenario, turn))[1]["metadata"]
            scenario.db.english = True
        seen.add(content["content"])
    assert not scenario.model_calls
    with scenario.db.transaction() as db:
        assert (
            db.execute("SELECT COUNT(*) FROM school_help_turns WHERE delivered=1").fetchone()[0]
            == 4
        )
        result = lessons.submit(
            db,
            "emma",
            exercise,
            LessonSubmission(
                submission_id="check",
                revision=0,
                response=LessonAnswer(answer="¼", reasoning="4 > 3"),
            ),
        )
        assert result.assisted
    scenario.db.scope_version += 1
    assert (await _events(scenario, turn))[0]["type"] == "protocol_error"


@pytest.mark.asyncio
async def test_parent_diagram_setting_applies_only_on_request_and_malformed_replay_fails_closed(
    scenario,
):
    _compare(scenario)
    scenario.db.diagram = True
    with scenario.db.transaction() as db:
        assert not lessons.view(db, "emma", scenario.view.session_id).help_turn
    turn = await _start(scenario)
    first = await _events(scenario, turn)
    assert first[1]["metadata"]["diagram"] == [3, 4]
    with scenario.db.transaction() as db:
        db.execute(
            """UPDATE school_exercises SET problem=json_set(problem,'$.left',-1) WHERE exercise_id=?""",
            (scenario.view.exercise.exercise_id,),
        )
    replay = await _events(scenario, turn)
    assert replay[0]["type"] == "protocol_error" and "diagram" not in repr(replay)
    with scenario.db.transaction() as db, pytest.raises(SchoolError, match="EXERCISE_UNAVAILABLE"):
        lessons.view(db, "emma", scenario.view.session_id)


@pytest.mark.asyncio
async def test_unavailable_provider_does_not_prevent_verified_local_methods(scenario):
    _compare(scenario)
    scenario.approved.add("tutoring")
    scenario.next_output.append('{"cue":"diagram","left":-2,"printed_page":43,"revision":0}')
    turn_id = await _start(scenario, "explain")
    failure = await _events(scenario, turn_id)
    assert failure[-1]["metadata"]["status"] == "failed"
    for event in failure:
        # Both server-issued IDs can legitimately begin with a 2 after the hyphen.
        assert event["session_id"] == scenario.view.session_id
        assert event["turn_id"] == turn_id
        assert "-2" not in repr(
            {k: v for k, v in event.items() if k not in {"session_id", "turn_id"}}
        )
    scenario.approved.clear()
    local = await _events(scenario, await _start(scenario, "steps", "local"))
    assert "Laske" in local[1]["content"] and len(scenario.model_calls) == 1
