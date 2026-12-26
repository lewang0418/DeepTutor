"""Access to the optional school landing page is stricter than host defaults."""

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
from starlette.routing import Match

from deeptutor.api.routers import auth
from deeptutor.modules import catalog
from deeptutor.services.auth import TokenPayload


@pytest.fixture
def client(monkeypatch):
    from deeptutor.api.routers.school_learning import router

    app = FastAPI()
    app.include_router(router, prefix="/api/school")
    monkeypatch.setattr(auth, "AUTH_ENABLED", True)
    monkeypatch.setattr(auth, "_install_request_workspace", lambda request: None)
    return TestClient(app)


URL = "/api/school/me/today"


def test_anonymous_and_disabled_auth(client, monkeypatch):
    assert client.get(URL).status_code == 401
    monkeypatch.setattr(auth, "decode_token", lambda token: None)
    assert client.get(URL, headers={"Authorization": "Bearer expired"}).status_code == 401
    monkeypatch.setattr(auth, "AUTH_ENABLED", False)
    assert client.get(URL).status_code == 403


def test_recheck_learner_and_module(client, monkeypatch, tmp_path):
    from deeptutor.multi_user import identity, paths
    from deeptutor.services import auth as accounts

    account = {"preset": "learner", "id": "a", "role": "user", "disabled": False}
    monkeypatch.setattr(paths, "SYSTEM_ROOT", tmp_path)
    monkeypatch.setattr(identity, "get_user_by_id", lambda uid: ("emma", account))
    monkeypatch.setattr(accounts, "get_user_info", lambda name: account)
    monkeypatch.setattr(accounts, "POCKETBASE_ENABLED", False)
    monkeypatch.setattr(auth, "get_user_by_id", lambda uid: ("emma", account))
    monkeypatch.setattr(auth, "decode_token", lambda token: TokenPayload("emma", "user", "a"))
    client.headers["Authorization"] = "Bearer synthetic"
    response = client.get(URL + "?dt_workspace=default")
    assert response.status_code == 200
    assert response.json() == {"assignments": []}
    assert "no-store" in response.headers["cache-control"]
    assert client.get(URL + "?student_id=b").status_code == 400
    account["preset"] = "standard"
    assert client.get(URL).status_code == 403
    account["preset"] = "learner"
    monkeypatch.setattr(catalog, "module_enabled", lambda name: False)
    assert client.get(URL).status_code == 404


def test_school_manifest():
    manifest = catalog.manifests()["school-learning"]
    assert manifest["navigation"] == ["/school"]
    assert manifest["routes"][0]["auth"] == "authenticated"
    assert catalog.module_for_path("deeptutor/school_learning/__init__.py") == "school-learning"


def test_school_restart_preserves_data_and_route_ownership(tmp_path, monkeypatch):
    from deeptutor.api.module_routes import mount_module_routes
    from deeptutor.api.router_loader import RouterLoader
    from deeptutor.modules import lifecycle

    for module in (catalog, lifecycle):
        monkeypatch.setattr(module, "state_path", lambda: tmp_path / "modules.json")
    retained = tmp_path / "learner.json"
    retained.write_bytes(b'{"learner":"synthetic"}')
    monkeypatch.setattr(auth, "AUTH_ENABLED", True)
    for action, expected in (("disable", 404), ("enable", 401)):
        lifecycle.change(action, "school-learning")
        app = FastAPI()
        loader = RouterLoader(app, lazy=True)
        mount_module_routes(app, loader)
        assert TestClient(app).get(URL).status_code == expected
        # OpenAPI expands every lazy router, including unrelated configured services.
        scope = {"type": "http", "method": "GET", "path": URL}
        owners = [route for route in app.routes if route.matches(scope)[0] == Match.FULL]
        assert len(owners) == (1 if action == "enable" else 0)
        assert retained.read_bytes() == b'{"learner":"synthetic"}'
