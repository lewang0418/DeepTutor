"""Household settings, consent and downstream effects use the same policy."""

from datetime import timedelta
import json

import pytest

from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database

PROFILE = {
    "age": 10,
    "grade": 4,
    "language": "fi",
    "english": False,
    "daily_minutes": 15,
    "objective": "Murtolukujen vertailu",
}


def test_preference_writes_and_effective_session(family):
    h = family
    path = "/students/" + h.ids["emma"] + "/preferences"
    parent = h.as_user("alex")
    response = parent.put(path, json=PROFILE)
    assert response.is_success
    for changes in (
        {"age": -1},
        {"age": True},
        {"grade": 5},
        {"language": "en"},
        {"objective": ""},
        {"daily_minutes": 0},
        {"diagnosis": "invalid"},
    ):
        assert parent.put(path, json={**PROFILE, **changes}).status_code == 422
    assert parent.put(path, json={"age": 10}).status_code == 422
    assert parent.get(path).json()["english"] is False
    assert h.as_user("kim").get(path).status_code == 403
    assert h.as_user("emma").put(path, json=PROFILE).status_code == 403
    effective = h.as_user("emma").get("/me/preferences").json()
    assert PROFILE.items() <= effective.items()
    assert h.as_user("lee").get("/me/preferences").json()["daily_minutes"] is None
    assert h.as_user("admin").get(path).status_code == 403


def test_time_is_independent(family):
    h = family
    h.as_user("admin").put(
        f"/admin/links/{h.ids['kim']}/{h.ids['emma']}",
        json={"permissions": ["manage_learning_profile"]},
    )
    path = "/students/" + h.ids["emma"] + "/preferences"
    assert h.as_user("kim").put(path, json=PROFILE).status_code == 403
    assert h.as_user("kim").put(path, json={**PROFILE, "daily_minutes": None}).is_success


def test_retention_and_deduplication(family, monkeypatch):
    from deeptutor.school_learning.security import cleanup, recent_events, record_event

    h = family
    e = h.ids["emma"]
    other = h.ids["lee"]
    start = database.now()
    path = "/students/" + e + "/controls"
    controls = {"reasoning": False, "progress": True, "retention_days": 2, "suggestions": True}
    assert h.as_user("alex").put(path, json=controls).is_success
    assert h.as_user("emma").get("/me/privacy").json()["reasoning"] is False
    assert h.as_user("lee").get("/me/privacy").json()["reasoning"] is True
    assert h.as_user("lee").put(path, json=controls).status_code == 403
    with database.transaction() as db:
        monkeypatch.setattr(database, "now", lambda: start)
        record_event(db, e, "a", "progress", "checked")
        record_event(db, e, "a", "progress", "checked")
        record_event(db, e, "b", "reasoning", "private")
        record_event(db, other, "a", "progress", "checked")
        assert len(recent_events(db, e)) == 1
        assert "private" not in list(db.iterdump()).__str__()
        monkeypatch.setattr(database, "now", lambda: start + timedelta(days=1))
        record_event(db, e, "c", "progress", "checked")
        monkeypatch.setattr(database, "now", lambda: start + timedelta(days=2, seconds=1))
        cleanup(db, e)
        cleanup(db, e)
        assert [row["event_id"] for row in recent_events(db, e)] == ["c"]
        assert [row["event_id"] for row in recent_events(db, other)] == ["a"]


def test_preferences_require_explicit_approval(family):
    from deeptutor.school_learning.security import record_event, settings, suggest_diagram

    h = family
    e = h.ids["emma"]
    path = "/students/" + e + "/diagram"
    for accept in (False, True):
        with database.transaction() as db:
            suggest_diagram(db, e)
            assert not settings(db, e).diagram
            assert not record_event(db, e, "evil", "diagnosis", "no")
        assert h.as_user("kim").put(path, json={"enabled": accept}).status_code == 403
        assert h.as_user("alex").get(path).json()["enabled"]
        assert h.as_user("alex").put(path, json={"enabled": accept}).is_success
        assert h.as_user("emma").get("/me/preferences").json()["diagram"] is accept
        assert not h.as_user("alex").get(path).json()["enabled"]


def test_purpose_bound_dispatch_and_revocation(family, monkeypatch):
    from deeptutor.school_learning.security import providers
    from deeptutor.services.llm.config import LLMConfig

    h = family
    e = h.ids["emma"]
    path = "/students/" + e + "/processing"
    config = LLMConfig(
        model="demo", api_key="fixture-secret", base_url="https://synthetic.invalid/api"
    )
    monkeypatch.setattr(providers, "configured", lambda purpose: config)
    response = h.as_user("alex").get(path)
    assert "fixture-secret" not in response.text
    rows = response.json()
    assert len(rows) == 6 and all(not row["enabled"] for row in rows)
    assert (
        h.as_user("alex")
        .put(
            path, json={"purpose": "translation", "enabled": True, "provider": "synthetic.invalid"}
        )
        .is_success
    )
    calls = []

    def dispatch(purpose):
        with database.transaction(write=False) as db:
            providers.authorized_config(db, e, purpose)
            calls.append((purpose, {"excerpt": "Laske kaksi puolikasta."}))

    for row in rows:
        if row["purpose"] == "translation":
            dispatch("translation")
        else:
            with pytest.raises(SchoolError):
                dispatch(row["purpose"])
    with database.transaction(write=False) as db, pytest.raises(SchoolError):
        providers.authorized_config(db, h.ids["lee"], "translation")
    assert (
        h.as_user("alex")
        .put(
            path, json={"purpose": "translation", "enabled": False, "provider": "synthetic.invalid"}
        )
        .is_success
    )
    for _ in range(2):
        with pytest.raises(SchoolError):
            dispatch("translation")
    assert calls == [("translation", {"excerpt": "Laske kaksi puolikasta."})]
    monkeypatch.setattr(providers, "configured", lambda purpose: None)
    assert (
        h.as_user("alex")
        .put(
            path, json={"purpose": "translation", "enabled": True, "provider": "synthetic.invalid"}
        )
        .status_code
        == 503
    )


def test_processing_does_not_return_after_removing_and_restoring_the_right(family, monkeypatch):
    from deeptutor.school_learning.security import providers
    from deeptutor.services.llm.config import LLMConfig

    h = family
    config = LLMConfig(
        model="demo", api_key="fixture-secret", base_url="https://synthetic.invalid/api"
    )
    monkeypatch.setattr(providers, "configured", lambda purpose: config)
    path = f"/students/{h.ids['emma']}/processing"
    link = f"/admin/links/{h.ids['alex']}/{h.ids['emma']}"
    choice = {"purpose": "recognition", "enabled": True, "provider": "synthetic.invalid"}
    assert h.as_user("alex").put(path, json=choice).is_success
    assert h.as_user("alex").get(path).json()[0]["enabled"]
    assert h.as_user("admin").put(link, json={"permissions": ["manage_learning_time"]}).is_success
    assert (
        h.as_user("admin")
        .put(link, json={"permissions": ["manage_external_processing"]})
        .is_success
    )
    assert not h.as_user("alex").get(path).json()[0]["enabled"]
    with database.transaction(write=False) as db, pytest.raises(SchoolError):
        providers.authorized_config(db, h.ids["emma"], "recognition")


@pytest.mark.parametrize(
    "endpoint",
    [
        "http://example.invalid",
        "ftp://127.0.0.1",
        "https://user:pw@example.invalid",
        "https://example.invalid?api_key=abc",
        "https://example.invalid:bad",
    ],
)
def test_processing_rejects_unprotected_or_ambiguous_destinations(endpoint):
    from deeptutor.school_learning.security.providers import host
    from deeptutor.services.llm.config import LLMConfig

    assert host(LLMConfig(model="demo", api_key="fixture-secret", base_url=endpoint)) is None


def test_nonlocal_school_requests_require_tls(family):
    from starlette.requests import HTTPConnection

    from deeptutor.api.routers.school_learning.dependencies import secure_transport

    for scheme in ("http", "https", "ws", "wss"):
        for host in ("127.0.0.1", "::1", "192.0.2.21"):
            request = HTTPConnection(
                {
                    "type": "websocket" if scheme.startswith("ws") else "http",
                    "server": ("example.invalid", 8001),
                    "path": "/api/school/me/today",
                    "headers": [],
                    "scheme": scheme,
                    "client": (host, 12345),
                }
            )
            assert secure_transport(request) is (host != "192.0.2.21" or scheme in ("https", "wss"))
    result = family.as_user("alex").get("/students", headers={"sec-fetch-site": "cross-site"})
    assert result.status_code == 403 and "no-store" in result.headers["cache-control"]
