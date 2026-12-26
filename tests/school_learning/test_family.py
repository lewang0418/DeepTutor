"""Cross-store provisioning and exact relationship checks."""

from uuid import uuid4

import pytest

from deeptutor.multi_user import guardians, identity
from deeptutor.services import auth


def request(username):
    return {"request_id": str(uuid4()), "username": username, "password": "temporary demo pass"}


def test_child_creation_idempotent_and_private(household):
    h = household
    h.grant("alex")
    h.grant("kim")
    data = request("ville")
    parent = h.as_user("alex")
    first = parent.post("/students", json=data)
    assert first.is_success
    assert "password" not in first.text
    assert first.json() == parent.post("/students", json=data).json()
    assert parent.post("/students", json={**data, "username": "elsewhere"}).status_code == 409
    assert parent.post("/students", json=request("emma")).status_code == 409
    assert parent.post("/students", json=request("ville")).status_code == 409
    assert parent.post("/students", json=request("aino")).is_success
    records = parent.get("/students").json()
    assert sorted(record["name"] for record in records) == ["aino", "ville"]
    assert len({record["student_id"] for record in records}) == 2
    assert len(guardians.list_relationships(guardian_user_id=h.ids["alex"])) == 2
    child_path = "/students/" + first.json()["student_id"]
    assert parent.get(child_path).json()["name"] == "ville"
    assert h.as_user("kim").get(child_path).status_code == 403
    assert h.as_user("emma").get(child_path).status_code == 403
    assert auth.authenticate("ville", data["password"]).user_id == first.json()["student_id"]


def test_partial_account_cannot_be_claimed(household, monkeypatch):
    h = household
    h.grant("alex")
    h.grant("kim")
    data = request("ville")
    with monkeypatch.context() as patch:

        def interrupted(*args, **kwargs):
            raise OSError("interrupted")

        patch.setattr(guardians, "authorize_guardian", interrupted)
        assert h.as_user("alex").post("/students", json=data).status_code == 503
    uid = identity.get_user("ville")["id"]
    assert auth.authenticate("ville", data["password"]) is None
    assert h.as_user("alex").get("/students").json() == []
    assert h.as_user("kim").post("/students", json=data).status_code == 409
    child = h.as_user("alex").post("/students", json=data)
    assert child.json()["student_id"] == uid
    assert len(guardians.list_relationships(learner_user_id=uid)) == 1


def test_rejected_credentials_not_echoed(household):
    h = household
    h.grant("alex")
    response = h.as_user("alex").post("/students", json={**request("leo"), "password": "secret"})
    assert response.status_code == 422
    assert "secret" not in response.text


PERMISSIONS = [
    "assign_materials",
    "manage_restrictions",
    "view_reports",
    "reset_credentials",
    "manage_learning_profile",
    "manage_learning_time",
    "manage_student_data",
    "manage_data_retention",
    "manage_external_processing",
]


def link(h, parent, child, permissions):
    return h.as_user("admin").put(
        f"/admin/links/{h.ids[parent]}/{h.ids[child]}", json={"permissions": permissions}
    )


@pytest.mark.parametrize("permission", PERMISSIONS)
def test_exact_grants(household, permission):
    from deeptutor.school_learning.errors import SchoolError
    from deeptutor.school_learning.security import require_parent
    from deeptutor.school_learning.storage.database import transaction

    h = household
    h.grant("alex")
    assert link(h, "alex", "emma", [permission]).is_success
    with transaction(write=False) as db:
        for other in PERMISSIONS:
            if other == permission:
                require_parent(db, h.ids["alex"], h.ids["emma"], other)
            else:
                with pytest.raises(SchoolError):
                    require_parent(db, h.ids["alex"], h.ids["emma"], other)
        with pytest.raises(SchoolError):
            require_parent(db, h.ids["alex"], h.ids["lee"], permission)


def test_one_revocation_does_not_change_second_parent(household):
    h = household
    path = "/students/" + h.ids["emma"]
    for parent in ("alex", "kim"):
        h.grant(parent)
        assert link(h, parent, "emma", ["manage_learning_profile"]).is_success
        assert h.as_user(parent).get(path).is_success
        assert (
            h.as_user(parent)
            .put(f"/admin/links/{h.ids[parent]}/{h.ids['emma']}", json={"permissions": PERMISSIONS})
            .status_code
            == 403
        )
    assert link(h, "alex", "emma", []).is_success
    assert h.as_user("alex").get(path).status_code == 403
    assert h.as_user("kim").get(path).is_success
    relationship = guardians.list_relationships(guardian_user_id=h.ids["kim"])[0]
    guardians.revoke_guardian(relationship["id"], revoked_by=h.ids["admin"])
    assert h.as_user("kim").get(path).status_code == 403
    guardians.authorize_guardian(h.ids["kim"], h.ids["emma"], {"view_reports"})
    assert h.as_user("kim").get(path).status_code == 403


def test_reload_recovers_only_own_unfinished_request(household, monkeypatch):
    h = household
    h.grant("alex")
    h.grant("kim")
    with monkeypatch.context() as patch:

        def fail(*args, **kwargs):
            raise OSError()

        patch.setattr(guardians, "authorize_guardian", fail)
        assert h.as_user("alex").post("/students", json=request("june")).status_code == 503
    uid = identity.get_user("june")["id"]
    assert h.as_user("kim").post("/students", json=request("june")).status_code == 409
    assert h.as_user("alex").post("/students", json=request("june")).json()["student_id"] == uid
    assert h.as_user("alex").post("/students", json=request("june")).status_code == 409


def test_independent_host_permissions_survive_link_changes(household):
    h = household
    h.grant("alex")
    assert link(h, "alex", "emma", ["assign_materials"]).is_success
    relation = guardians.list_relationships()[0]
    guardians.update_guardian_permissions(
        relation["id"], {"assign_materials", "reset_credentials"}, expected={"assign_materials"}
    )
    assert link(h, "alex", "emma", ["manage_student_data", "view_reports"]).is_success
    assert guardians.relationship_by_id(relation["id"])["permissions"] == [
        "reset_credentials",
        "view_reports",
    ]
    assert link(h, "alex", "emma", []).is_success
    current = guardians.relationship_by_id(relation["id"])
    assert current["permissions"] == ["reset_credentials"] and not current["revoked_at"]


def test_host_grants_never_precede_an_authorised_school_commit(household, monkeypatch):
    from deeptutor.school_learning.application import enrollment

    h = household
    h.grant("alex")

    def fail(*args, **kwargs):
        raise OSError()

    with monkeypatch.context() as patch:
        patch.setattr(enrollment, "audit", fail)
        assert link(h, "alex", "emma", ["view_reports"]).status_code == 503
        assert not guardians.guardian_can_access(h.ids["alex"], h.ids["emma"], "view_reports")
    with monkeypatch.context() as patch:
        patch.setattr(guardians, "update_guardian_permissions", fail)
        assert link(h, "alex", "emma", ["view_reports"]).status_code == 503
        assert h.as_user("alex").get("/students").json() == []
    enrollment.reconcile_links()
    enrollment.reconcile_links()
    assert guardians.guardian_can_access(h.ids["alex"], h.ids["emma"], "view_reports")
    assert link(h, "alex", "emma", []).is_success
    assert not guardians.guardian_can_access(h.ids["alex"], h.ids["emma"], "view_reports")


def test_same_request_in_two_tabs_creates_one_learner(household):
    from concurrent.futures import ThreadPoolExecutor

    from deeptutor.school_learning.application.enrollment import create_student

    h = household
    h.grant("alex")
    body = request("Pauli")
    with ThreadPoolExecutor(max_workers=2) as pool:
        result = list(pool.map(lambda _: create_student(h.ids["alex"], **body), range(2)))
    assert result[0] == result[1]
    assert len(guardians.list_relationships(learner_user_id=result[0].student_id)) == 1
