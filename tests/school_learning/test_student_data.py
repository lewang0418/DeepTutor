"""Corrections, deletion and cleanup use opaque IDs, including on retries."""

from datetime import timedelta

import pytest

from deeptutor.school_learning.security import record_event, settings
from deeptutor.school_learning.storage import database


def seed(h):
    with database.transaction() as db:
        for name in ("emma", "lee"):
            who = h.ids[name]
            record_event(db, who, "history", "progress", name + "-history")
            record_event(db, who, "derived", "diagram", "pending")
            asset = database.asset_dir(who) / "uploads" / "example.txt"
            asset.parent.mkdir(parents=True)
            asset.write_text(name)
    return "/students/" + h.ids["emma"] + "/data"


def test_inspect_correct_and_minimal_permissions(family):
    h = family
    path = seed(h)
    for name in ("admin", "kim", "emma", "lee"):
        guest = h.as_user(name)
        assert guest.get(path).status_code == 403
        assert guest.patch(path, json={"age": 11}).status_code == 403
        assert guest.request("DELETE", path, json={"previous": None}).status_code == 403
    data = h.as_user("alex").get(path)
    assert "emma-history" in data.text and "lee-history" not in data.text
    assert "no-store" in data.headers["cache-control"]
    assert data.json()["previous"] is None
    h.as_user("admin").put(
        f"/admin/links/{h.ids['kim']}/{h.ids['emma']}",
        json={"permissions": ["manage_student_data"]},
    )
    parent = h.as_user("kim")
    assert parent.patch(path, json={"age": 11, "english": False}).status_code == 422
    assert parent.patch(path, json={"age": 11}).is_success
    assert parent.get(path).json()["preferences"]["age"] == 11
    assert h.as_user("emma").get("/me/preferences").json()["age"] == 11
    assert h.as_user("lee").get("/me/preferences").json()["age"] == 10


def test_block_and_retry_cleanup_without_resetting_consent(family, monkeypatch):
    from deeptutor.school_learning.application import student_data

    h = family
    path = seed(h)
    e = h.ids["emma"]
    other = h.ids["lee"]
    controls = {"reasoning": False, "progress": True, "suggestions": True, "retention_days": 3}
    parent = h.as_user("alex")
    assert parent.put(f"/students/{e}/controls", json=controls).is_success
    assert parent.patch(path, json={"age": 11}).is_success
    with monkeypatch.context() as patch:

        def interrupted(*args):
            raise OSError("unavailable")

        patch.setattr(student_data, "remove_assets", interrupted)
        removal = parent.request("DELETE", path, json={"previous": None})
        assert removal.status_code == 200 and removal.json()["pending"] is True
        assert parent.get(f"/students/{e}/preferences").status_code == 403
        assert h.as_user("emma").get("/me/today").status_code == 403
        assert h.as_user("lee").get("/me/today").is_success
        with database.transaction(write=False) as db:
            assert not db.execute("SELECT 1 FROM school_events WHERE student_id=?", (e,)).fetchone()
            assert db.execute("SELECT pending FROM school_deletions").fetchone()[0]
        assert database.asset_dir(e).exists()
    parent = h.as_user("alex")
    response = parent.request("DELETE", path, json={"previous": None})
    assert response.json()["pending"] is False
    assert not database.asset_dir(e).exists()
    assert database.asset_dir(other).joinpath("uploads/example.txt").read_text() == "lee"
    restored = parent.get(path).json()
    assert restored["previous"] and not restored["events"] and restored["preferences"]["age"] == 10
    assert parent.get(f"/students/{e}/controls").json() == controls
    with database.transaction() as db:
        assert settings(db, e).reasoning is False
        record_event(db, e, "new", "progress", "afterwards")
        marker = db.execute("SELECT * FROM school_deletions").fetchone()
        assert set(marker.keys()) == {"student_id", "deleted_at", "pending"}
    # A duplicate late response cannot erase newer data.
    assert parent.request("DELETE", path, json={"previous": None}).is_success
    assert "afterwards" in parent.get(path).text
    assert parent.request("DELETE", path, json={"previous": restored["previous"]}).is_success
    assert "afterwards" not in parent.get(path).text


def test_cleanup_stays_in_owned_directory_and_restarts(family, tmp_path):
    from deeptutor.school_learning.application import student_data

    path = seed(family)
    student = family.ids["emma"]
    asset = database.asset_dir(student)
    outside = tmp_path / "other"
    outside.mkdir()
    (outside / "keep").write_text("intact")
    (asset / "unexpected").symlink_to(outside, target_is_directory=True)
    family.as_user("alex").request("DELETE", path, json={"previous": None})
    student_data.maintain()
    student_data.maintain()
    assert (outside / "keep").read_text() == "intact"
    assert not asset.exists()


def test_repeatable_retention_sweep(family, monkeypatch):
    from deeptutor.school_learning.application import student_data

    path = seed(family)
    future = database.now() + timedelta(days=91)
    monkeypatch.setattr(database, "now", lambda: future)
    student_data.maintain()
    student_data.maintain()
    assert not family.as_user("alex").get(path).json()["events"]
    with database.transaction(write=False) as db:
        assert db.execute("SELECT count(*) FROM school_events").fetchone()[0] == 0


@pytest.mark.parametrize("minutes", [1, 15, None])
def test_time_only_permission(family, minutes):
    h = family
    h.as_user("admin").put(
        f"/admin/links/{h.ids['kim']}/{h.ids['emma']}",
        json={"permissions": ["manage_learning_time"]},
    )
    path = "/students/" + h.ids["emma"]
    parent = h.as_user("kim")
    assert parent.get(path + "/preferences").status_code == 403
    assert parent.put(path + "/daily", json={"daily_minutes": minutes}).is_success
    assert parent.get(path + "/daily").json() == {"daily_minutes": minutes}
    assert h.as_user("emma").get("/me/preferences").json()["daily_minutes"] == minutes
    assert h.as_user("lee").get("/me/preferences").json()["daily_minutes"] is None
