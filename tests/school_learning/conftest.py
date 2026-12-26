"""Isolated household fixture exercising host identities and guardian relationships."""

from dataclasses import dataclass
import secrets

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from deeptutor.api.routers import auth
from deeptutor.multi_user import grants, guardians, identity, paths
from deeptutor.services import auth as accounts


@dataclass
class Household:
    client: TestClient
    ids: dict[str, str]
    tokens: dict[str, str]

    def as_user(self, username: str) -> TestClient:
        self.client.headers["Authorization"] = "Bearer " + self.tokens[username]
        return self.client

    def grant(self, username: str) -> None:
        assert (
            self.as_user("admin")
            .put("/admin/parents/" + self.ids[username], json={"enabled": True})
            .status_code
            == 200
        )


@pytest.fixture
def household(tmp_path, monkeypatch):
    from deeptutor.api.routers.school_learning import router

    root = tmp_path / "data" / "system"
    monkeypatch.setattr(paths, "SYSTEM_ROOT", root)
    monkeypatch.setattr(paths, "_legacy_migration_done", True)
    monkeypatch.setattr(identity, "USERS_FILE", root / "auth/users.json")
    monkeypatch.setattr(identity, "LEGACY_USERS_FILE", tmp_path / "legacy.json")
    monkeypatch.setattr(identity, "_env_bootstrap_admin", lambda: ("", ""))
    monkeypatch.setattr(guardians, "GUARDIANS_FILE", root / "guardians.json")
    monkeypatch.setattr(grants, "GRANTS_DIR", root / "grants")
    monkeypatch.setattr(grants, "ensure_system_dirs", lambda: None)
    for module in (auth, accounts):
        monkeypatch.setattr(module, "AUTH_ENABLED", True)
        monkeypatch.setattr(module, "POCKETBASE_ENABLED", False)
    monkeypatch.setattr(accounts, "AUTH_SECRET", secrets.token_hex(32))
    monkeypatch.setattr(accounts, "AUTH_USERNAME", "")
    monkeypatch.setattr(accounts, "AUTH_PASSWORD_HASH", "")
    monkeypatch.setattr(auth, "_install_request_workspace", lambda request: None)
    monkeypatch.setattr(auth, "_install_current_user", lambda user: None)
    ids = {}
    tokens = {}
    for username in ("admin", "alex", "kim", "emma", "lee"):
        preset = "learner" if username in {"emma", "lee"} else "standard"
        record = identity.save_user(username, "unusable", preset=preset)
        ids[username] = record["id"]
        tokens[username] = accounts.create_token(username, record["role"])
    app = FastAPI()
    app.include_router(router, prefix="/api/school")
    with TestClient(app, base_url="https://testserver/api/school/") as client:
        yield Household(client, ids, tokens)


@pytest.fixture
def family(household):
    h = household
    h.grant("alex")
    h.grant("kim")
    permissions = [
        "manage_learning_profile",
        "manage_learning_time",
        "manage_student_data",
        "manage_data_retention",
        "manage_external_processing",
        "view_reports",
        "assign_materials",
    ]
    for child in ("emma", "lee"):
        assert (
            h.as_user("admin")
            .put(f"/admin/links/{h.ids['alex']}/{h.ids[child]}", json={"permissions": permissions})
            .is_success
        )
    return h
