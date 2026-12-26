"""No data access follows from administrator or adult status alone."""

import sqlite3

import pytest

from deeptutor.multi_user import identity, paths


def test_grant_revoke_and_minimal_audit(household):
    h = household
    assert h.as_user("admin").get("/students").status_code == 403
    assert h.as_user("alex").get("/students").status_code == 403
    h.grant("alex")
    response = h.as_user("alex").get("/students")
    assert response.status_code == 200
    assert response.json() == []
    assert "no-store" in response.headers["cache-control"]
    assert (
        h.as_user("admin")
        .put("/admin/parents/" + h.ids["alex"], json={"enabled": False})
        .is_success
    )
    assert h.as_user("alex").get("/students").status_code == 403
    with sqlite3.connect(paths.SYSTEM_ROOT / "school-learning/school_learning.sqlite3") as db:
        events = db.execute(
            "SELECT actor_id,target_id,action,occurred_at FROM school_audit ORDER BY rowid"
        ).fetchall()
    assert [row[:3] for row in events] == [
        (h.ids["admin"], h.ids["alex"], "grant_parent"),
        (h.ids["admin"], h.ids["alex"], "revoke_parent"),
    ]
    assert all(row[3].endswith("+00:00") for row in events)


@pytest.mark.parametrize(
    "actor,target", [("alex", "alex"), ("admin", "emma"), ("admin", "admin"), ("emma", "alex")]
)
def test_parent_authority_requires_admin_and_eligible_target(household, actor, target):
    h = household
    h.grant("kim")
    result = h.as_user(actor).put("/admin/parents/" + h.ids[target], json={"enabled": True})
    assert result.status_code == 403
    assert h.as_user("kim").get("/students").json() == []
    assert h.as_user(target).get("/students").status_code == 403
    assert h.as_user("kim").get("/admin/accounts").status_code == 403


def test_admin_sees_only_accounts_and_grants(household):
    h = household
    h.grant("alex")
    accounts = h.as_user("admin").get("/admin/accounts").json()
    assert {row["name"] for row in accounts if row["parent"]} == {"alex"}
    assert all(set(row) == {"name", "user_id", "parent", "learner"} for row in accounts)
    identity.set_role("admin", "user")
    assert h.as_user("admin").get("/admin/accounts").status_code == 403


def test_today_checks_the_browser_principal_in_addition_to_the_cookie(household):
    h = household
    learner = h.as_user("emma")
    stale = learner.get("/me/today", headers={"X-School-Principal": h.ids["lee"]})
    assert stale.status_code == 403 and h.ids["lee"] not in stale.text
    assert "no-store" in stale.headers["cache-control"]
    assert learner.get("/me/today", headers={"X-School-Principal": h.ids["emma"]}).is_success


def test_stale_parent_tab_cannot_act_as_another_signed_in_parent(family):
    h = family
    parent = h.as_user("alex")
    response = parent.put(
        f"/students/{h.ids['emma']}/controls",
        headers={"X-School-Principal": h.ids["kim"]},
        json={"progress": False, "reasoning": False, "suggestions": False, "retention_days": 1},
    )
    assert response.status_code == 403
    assert parent.get(f"/students/{h.ids['emma']}/controls").json()["progress"] is True
