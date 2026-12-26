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


def _enable_choice(notices, purpose):
    row = next(item for item in notices if item["purpose"] == purpose)
    return {
        "provider": row["provider"],
        "purpose": purpose,
        "approval_token": row["approval_token"],
        "enabled": True,
    }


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
    choice = _enable_choice(rows, "translation")
    assert h.as_user("alex").put(path, json=choice).is_success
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
    assert h.as_user("alex").put(path, json=choice).status_code == 503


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
    choice = _enable_choice(h.as_user("alex").get(path).json(), "recognition")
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


def test_processing_approval_matches_reviewed_config_account_and_last_decision(family, monkeypatch):
    from dataclasses import replace

    from deeptutor.school_learning.security import providers
    from deeptutor.services.llm.config import LLMConfig

    h = family
    child = h.ids["emma"]
    path = f"/students/{child}/processing"
    original = LLMConfig(
        model="private-model",
        api_key="fixture-secret",
        base_url="https://synthetic.invalid/private-path",
    )
    active = original
    monkeypatch.setattr(providers, "configured", lambda purpose: active)
    path_for_kim = f"/admin/links/{h.ids['kim']}/{child}"
    assert (
        h.as_user("admin")
        .put(path_for_kim, json={"permissions": ["manage_external_processing"]})
        .is_success
    )
    response = h.as_user("alex").get(path)
    choice = _enable_choice(response.json(), "recognition")
    assert len(choice["approval_token"]) == 64
    for secret in ("fixture-secret", "private-model", "private-path", "effective_url"):
        assert secret not in response.text
    assert h.as_user("kim").put(path, json=choice).status_code == 409
    client = h.as_user("alex")
    assert client.put(f"/students/{h.ids['lee']}/processing", json=choice).status_code == 409
    for changed in (
        {"approval_token": None},
        {"approval_token": "0" * 64},
        {"purpose": "translation"},
    ):
        assert client.put(path, json={**choice, **changed}).status_code == 409
    for active in (
        replace(original, model="other"),
        replace(original, effective_url="https://synthetic.invalid/other"),
    ):
        denied = client.put(path, json=choice)
        assert denied.status_code == 409 and "other" not in denied.text
        assert not client.get(path).json()[0]["enabled"]
    active = original
    current = _enable_choice(client.get(path).json(), "recognition")
    assert client.put(path, json=current).is_success
    # A stale attempt must leave another tab's current decision intact.
    assert client.put(path, json=current).status_code == 409
    for _ in range(2):
        assert client.get(path).json()[0]["enabled"]
        with database.transaction() as db:
            assert providers.authorized_config(db, child, "recognition") == original
    # Withdrawal must not resolve the provider, even after its settings disappear.
    with monkeypatch.context() as offline:
        offline.setattr(
            providers, "configured", lambda purpose: pytest.fail("reference after stop")
        )
        assert client.put(
            path, json={"purpose": "recognition", "provider": None, "enabled": False}
        ).is_success
    assert client.put(path, json=current).status_code == 409
    assert not client.get(path).json()[0]["enabled"]


@pytest.mark.parametrize("change", ["model", "offline", "destination"])
def test_observed_config_change_never_reactivates_prior_consent(family, monkeypatch, change):
    from dataclasses import replace

    from deeptutor.school_learning.security import providers
    from deeptutor.services.llm.config import LLMConfig

    child = family.ids["emma"]
    path = f"/students/{child}/processing"
    client = family.as_user("alex")
    original = LLMConfig(model="demo", api_key="test-key", base_url="https://synthetic.invalid/a")
    active = original
    monkeypatch.setattr(providers, "configured", lambda purpose: active)
    choice = _enable_choice(client.get(path).json(), "recognition")
    assert client.put(path, json=choice).is_success
    if change == "model":
        active = replace(original, model="changed")
        with database.transaction() as db, pytest.raises(SchoolError):
            providers.authorized_config(db, child, "recognition")
    else:
        active = (
            None
            if change == "offline"
            else replace(original, effective_url="https://synthetic.invalid/b")
        )
        assert not client.get(path).json()[0]["enabled"]
    active = original
    assert not client.get(path).json()[0]["enabled"]
    with database.transaction(write=False) as db, pytest.raises(SchoolError):
        providers.authorized_config(db, child, "recognition")
    assert client.put(path, json=_enable_choice(client.get(path).json(), "recognition")).is_success


def test_settings_replacement_invalidates_only_related_notices(family, monkeypatch, tmp_path):
    from deeptutor.multi_user import paths
    from deeptutor.school_learning.security import providers
    from deeptutor.services.llm.config import LLMConfig
    from deeptutor.services.path_service import PathService

    service = PathService(workspace_root=tmp_path / "synthetic")
    monkeypatch.setattr(paths, "get_admin_path_service", lambda: service)
    folder = service.get_settings_dir()
    folder.mkdir(parents=True, exist_ok=True)
    catalog = service.get_settings_file("model_catalog")
    parsing = service.get_settings_file("document_parsing")
    for file in (catalog, parsing):
        file.write_text('{"provider":"synthetic"}')
    client = family.as_user("alex")
    child = family.ids["emma"]
    path = f"/students/{child}/processing"
    config = LLMConfig(model="demo", api_key="test-key", base_url="https://synthetic.invalid/a")
    monkeypatch.setattr(providers, "configured", lambda purpose: config)
    for purpose in ("recognition", "translation"):
        assert client.put(path, json=_enable_choice(client.get(path).json(), purpose)).is_success
    before = {f.name: f.stat().st_mtime_ns for f in folder.iterdir()}
    for _ in range(2):
        assert {r["purpose"] for r in client.get(path).json() if r["enabled"]} == {
            "recognition",
            "translation",
        }
        with database.transaction() as db:
            assert providers.authorized_config(db, child, "recognition") == config
    assert {f.name: f.stat().st_mtime_ns for f in folder.iterdir()} == before
    service.get_settings_file("auth").write_text("{}")
    assert sum(r["enabled"] for r in client.get(path).json()) == 2
    # Model and path A can return between observations after a settings save.
    for file in (parsing, catalog):
        fresh = file.with_suffix(".new")
        fresh.write_text(file.read_text())
        fresh.replace(file)
        with database.transaction() as db, pytest.raises(SchoolError):
            providers.authorized_config(
                db, child, "recognition" if file == parsing else "translation"
            )
        enabled = {r["purpose"] for r in client.get(path).json() if r["enabled"]}
        assert enabled == ({"translation"} if file == parsing else set())
