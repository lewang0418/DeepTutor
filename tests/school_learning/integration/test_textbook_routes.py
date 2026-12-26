"""Private source operations over the same FastAPI dependencies as the application."""

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from deeptutor.api.routers.school_learning import dependencies, textbooks
from deeptutor.school_learning import security
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.ingestion import documents
from deeptutor.school_learning.jobs import imports
from deeptutor.school_learning.security import providers
from deeptutor.school_learning.storage import database
from tests.school_learning.test_book_recognition import photograph


@pytest.fixture
def book_api(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "school_root", lambda: tmp_path / "secure")
    with database.transaction() as db:
        db.execute("INSERT INTO school_students(student_id) VALUES('emma')")
    actor = ["alex"]

    def permit(db, parent, student, permission):
        if (parent, student, permission) != ("alex", "emma", "assign_materials"):
            raise SchoolError("ACCESS_DENIED")

    def refuse(*args):
        raise SchoolError("ACCESS_DENIED")

    monkeypatch.setattr(security, "require_parent", permit)
    monkeypatch.setattr(providers, "authorized_config", refuse)
    monkeypatch.setattr(
        imports, "run_in_isolated_process_sync", lambda _, *args, **kwargs: documents.render(*args)
    )
    app = FastAPI()
    app.include_router(textbooks.router, prefix="/api/school")
    app.dependency_overrides[dependencies.parent_id] = lambda: actor[0]
    with TestClient(app, base_url="https://testserver/api/school/") as client:
        yield client, actor


def test_upload_review_verify_and_revoke(book_api):
    client, actor = book_api
    metadata = {
        "title": "Matematiikka 4",
        "student_id": "emma",
        "grade": 4,
        "subject": "mathematics",
    }
    created = client.post("textbooks", json=metadata)
    assert created.status_code == 200
    book_id = created.json()["book_id"]
    assert client.get("textbooks?student_id=emma").json() == [created.json()]
    options = {"batch_id": "batch", "item_id": "p1", "position": 0}
    upload = client.post(
        f"textbooks/{book_id}/imports",
        data=options,
        files={"file": ("a.png", photograph(), "image/png")},
    )
    assert upload.status_code == 202 and upload.json()["status"] == "queued"
    job = upload.json()["import_id"]
    assert client.get(f"imports/{job}").json()["status"] == "review"
    pages = f"textbooks/{book_id}/pages"
    current = client.get(pages).json()["pages"][0]
    page = f"pages/{current['page_id']}"
    content = current["content"]
    content["printed"] = 42
    content["regions"][0]["text"] = "Vertaile 1/3 ja 1/4."
    content["regions"][0]["concepts"] = ["unit_comparison"]
    content["issues"] = []
    assert client.patch(page, json={"revision": 1, "content": content}).json()["revision"] == 2
    assert client.post(page + "/verify", json={"revision": 1}).status_code == 409
    assert client.post(page + "/verify", json={"revision": 2}).json()["verified"]
    assert len(client.get(f"textbooks/{book_id}/verified").json()) == 1
    source = page + "/source?revision=3"
    preview = client.get(source)
    assert preview.headers["content-type"] == "image/png"
    assert "no-store" in preview.headers["cache-control"]
    assert "noindex" in preview.headers["x-robots-tag"]
    assert client.get(page + "/first-pass").json()["printed"] is None
    actor[0] = "unrelated"
    for path in [
        source,
        source + "&thumbnail=true",
        pages,
        f"imports/{job}",
        page + "/first-pass",
        f"textbooks/{book_id}/verified",
    ]:
        response = client.get(path)
        assert response.status_code == 404 and b"Matematiikka" not in response.content
    assert client.get("textbooks?student_id=emma").status_code == 403
    assert client.patch(page, json={"revision": 3, "content": content}).status_code == 404


def test_real_learner_and_sibling_never_receive_an_unassigned_source(family, monkeypatch):
    def offline(*args):
        raise SchoolError("ACCESS_DENIED")

    monkeypatch.setattr(providers, "authorized_config", offline)
    h = family
    parent = h.as_user("alex")
    metadata = {
        "title": "Laskutaito",
        "student_id": h.ids["emma"],
        "grade": 4,
        "subject": "mathematics",
    }
    created = parent.post("textbooks", json=metadata)
    assert created.is_success, created.text
    book_id = created.json()["book_id"]
    options = {"batch_id": "batch", "item_id": "p1", "position": 0}
    upload = parent.post(
        f"textbooks/{book_id}/imports",
        data=options,
        files={"file": ("a.png", photograph(), "image/png")},
    )
    assert upload.status_code == 202
    current = parent.get(f"textbooks/{book_id}/pages").json()["pages"][0]
    page = f"pages/{current['page_id']}/source?revision=1"
    assert parent.get(page).is_success
    assert not parent.get("textbooks", params={"student_id": h.ids["lee"]}).json()
    for user in ("emma", "lee", "admin", "kim"):
        denied = h.as_user(user).get(page)
        assert denied.status_code in {403, 404}
        assert "no-store" in denied.headers["cache-control"]
    h.client.headers.pop("Authorization")
    assert h.client.get(page).status_code == 401
    assert (
        h.as_user("admin")
        .put(
            f"/admin/links/{h.ids['alex']}/{h.ids['emma']}", json={"permissions": ["view_reports"]}
        )
        .is_success
    )
    assert h.as_user("alex").get(page).status_code == 404
    assert h.as_user("alex").get(f"imports/{upload.json()['import_id']}").status_code == 404


def test_expired_pending_page_not_readable_or_verifiable_before_maintenance(book_api, monkeypatch):
    from datetime import timedelta

    from deeptutor.school_learning.security import privacy

    client, _ = book_api
    now = [database.now()]
    monkeypatch.setattr(database, "now", lambda: now[0])
    metadata = {"title": "Laskutaito", "student_id": "emma", "grade": 4, "subject": "mathematics"}
    book = client.post("textbooks", json=metadata).json()["book_id"]
    upload = client.post(
        f"textbooks/{book}/imports",
        data={"batch_id": "batch", "item_id": "p1", "position": 0},
        files={"file": ("a.png", photograph(), "image/png")},
    )
    assert upload.status_code == 202
    path = f"textbooks/{book}/pages"
    current = client.get(path).json()["pages"][0]
    page = f"pages/{current['page_id']}"
    with database.transaction(write=False) as db:
        retention = privacy.settings(db, "emma").retention_days
    now[0] += timedelta(days=retention)
    with database.transaction(write=False) as db:
        # Keep the transaction independent of maintenance. The row still exists on disk.
        assert db.execute("SELECT COUNT(*) FROM school_pages").fetchone()[0] == 1
    assert client.get(path).json()["pages"] == []
    assert client.get("textbooks?student_id=emma").json()[0]["page_count"] == 0
    for request in (
        client.get(f"imports/{upload.json()['import_id']}"),
        client.get(page + "/source?revision=1"),
        client.get(page + "/first-pass"),
        client.patch(page, json={"revision": 1, "content": current["content"]}),
        client.post(page + "/verify", json={"revision": 1}),
    ):
        assert request.status_code == 404
        assert request.headers.get("content-type", "").startswith("application/json")
