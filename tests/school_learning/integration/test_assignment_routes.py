"""Authenticated guardian, student and sibling journeys through FastAPI."""

from datetime import datetime, timedelta, timezone
from io import BytesIO
from uuid import uuid4

from PIL import Image
import pytest

from deeptutor.school_learning.application import assignment_service as service
from deeptutor.school_learning.application import textbook_service as books
from deeptutor.school_learning.contracts.textbooks import SchoolPageEdit
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database
from tests.school_learning.assignment_fixtures import GOAL, OTHER, material, plan, top


@pytest.fixture
def book(family, monkeypatch):
    return material(family, monkeypatch)


def create(h, book, configuration=None, *, owner="alex", learner="emma", key=None):
    data = {
        "request_id": key or uuid4().hex,
        "book_id": book.book.book_id,
        "plan": configuration or plan(),
    }
    return h.as_user(owner).post(f"/students/{h.ids[learner]}/assignments", json=data)


def preview(h, item, selection=None, *, owner="alex"):
    payload = {"version": item["version"]}
    if selection is not None:
        payload["selection"] = selection
    return h.as_user(owner).post(f"/assignments/{item['assignment_id']}/preview", json=payload)


def confirm(h, item, *, owner="alex", action="publish"):
    return h.as_user(owner).post(
        f"/assignments/{item['assignment_id']}/{action}",
        json={"version": item["version"], "preview_id": item["preview_id"]},
    )


def published(h, book, configuration=None):
    drafted = create(h, book, configuration)
    assert drafted.is_success, drafted.text
    checked = preview(h, drafted.json())
    assert checked.is_success and checked.json()["preview_id"], checked.text
    ready = confirm(h, checked.json())
    assert ready.is_success, ready.text
    return ready.json()


def test_selection_draft_preview_publish_retries_and_today(family, book):
    h = family
    key = uuid4().hex
    configuration = plan(42, 49)
    configuration["selection"]["pages"] = [45]
    draft = create(h, book, configuration, key=key).json()
    assert draft["status"] == "draft" and len(draft["references"]) == 8 and not draft["issues"]
    assert create(h, book, configuration, key=key).json() == draft
    assert create(h, book, plan(), key=key).status_code == 409
    aid = draft["assignment_id"]
    assert h.as_user("emma").get("/me/today").json() == {"assignments": []}
    assert h.as_user("emma").get("/me/assignments/" + aid).status_code == 404
    assert h.as_user("emma").get("/assignments/" + aid).status_code == 403
    assert h.as_user("alex").get("/assignments/" + aid).json() == draft
    assert create(h, book, learner="lee").status_code == 404
    assert create(h, book, owner="kim").status_code == 403
    checked = preview(h, draft).json()
    assert checked["preview_id"] and checked["plan"]["deadline"] == "2027-01-08"
    assert confirm(h, checked, owner="kim").status_code in {403, 404}
    result = confirm(h, checked)
    assert result.is_success, result.text
    assert confirm(h, checked).json() == result.json()
    assert result.json()["status"] == "published" and result.json()["scope_version"] == 1
    assert h.as_user("lee").get("/me/today").json() == {"assignments": []}
    assert h.as_user("lee").get("/me/assignments/" + aid).status_code == 404
    summaries = h.as_user("emma").get("/me/today").json()["assignments"]
    assert len(summaries) == 1
    detail = h.as_user("emma").get("/me/assignments/" + aid)
    assert detail.json() == summaries[0]
    assert (
        detail.json()["objectives"][0]["goal"] == GOAL
        and detail.json()["objectives"][0]["target"] == 3
    )
    assert detail.json()["balance"]["remaining_seconds"] == 900
    assert (
        "Salainen" not in detail.text
        and "request_id" not in detail.text
        and "student_id" not in detail.text
    )
    assert h.as_user("emma").get("/me/today?student_id=lee").status_code == 400


def test_invalid_and_incomplete_selection_never_publishes(family, monkeypatch):
    h = family
    book = material(h, monkeypatch, pending=45)
    draft = create(h, book, plan(42, 50)).json()
    assert {issue["printed"] for issue in draft["issues"]} == {45, 50}
    assert not preview(h, draft).json()["preview_id"]
    assert confirm(h, draft | {"preview_id": "arbitrary"}).status_code == 409
    for changes in (
        {"deadline": "2027-02-29"},
        {"target": 6},
        {"policy": {"mode": "limited", "allowance_seconds": 900}},
    ):
        assert create(h, book, plan() | changes).status_code == 422
    for changes in (
        {"goals": []},
        {"deadline": None},
        {"selection": {}},
        {"goals": [{"concept": "equivalence", "goal": "Unapproved"}]},
    ):
        invalid = create(h, book, plan() | changes).json()
        assert invalid["issues"] and not preview(h, invalid).json()["preview_id"]
    assert h.as_user("emma").get("/me/today").json() == {"assignments": []}


def test_targets_and_policy_round_trip_and_foreign_grant(family, book):
    h = family
    base = f"/students/{h.ids['emma']}"
    parent = h.as_user("alex")
    settings = parent.get(base + "/preferences").json() | {"daily_minutes": 15}
    assert parent.put(base + "/preferences", json=settings).is_success
    assert parent.get(base + "/assignments").json()["daily_minutes"] == 15
    draft = create(h, book, plan() | {"policy": None}).json()
    path = "/assignments/" + draft["assignment_id"]
    stale = draft["version"]
    for i, mode in enumerate(("strict", "limited", "flexible", "limited", "strict"), 1):
        next_plan = plan(mode=mode) | {"target": i}
        response = parent.put(path, json={"version": draft["version"], "plan": next_plan})
        assert response.is_success, response.text
        draft = response.json()
        assert draft["plan"] == parent.get(path).json()["plan"]
        assert draft["plan"]["target"] == i and draft["plan"]["policy"] == next_plan["policy"]
    assert parent.put(path, json={"version": stale, "plan": plan()}).status_code == 409
    assert parent.get(base + "/preferences").json() == settings
    assert (
        h.as_user("admin")
        .put(
            f"/admin/links/{h.ids['kim']}/{h.ids['emma']}",
            json={"permissions": ["assign_materials"]},
        )
        .is_success
    )
    assert create(h, book, owner="kim").status_code == 403
    update = h.as_user("kim").put(
        path, json={"version": draft["version"], "plan": plan(mode="flexible")}
    )
    assert update.status_code == 403
    assert h.as_user("alex").get(path).json() == draft


@pytest.mark.parametrize("mode", ["strict", "flexible", "limited"])
def test_scoped_text_and_visual_boundary_with_interrupted_access(family, book, mode):
    h = family
    ref = book.pages[0]
    item = published(h, book, plan(mode=mode) | {"selection": {"regions": [top(ref)]}})
    aid = item["assignment_id"]
    path = f"/assignments/{aid}/pages/{ref.page_id}/source?scope_version=1"
    with database.transaction(write=False) as db:
        scope = service.resolve_scope(db, h.ids["emma"], aid, 1)
        assert [s.printed for s in scope.sources] == [42] and scope.sources[0].section == "Vertailu"
        assert "Salainen" not in scope.model_dump_json()
        assert service.assigned_scopes(db, h.ids["emma"]) == [scope]
    source = h.as_user("emma").get(path)
    assert source.status_code == 200 and source.headers["content-type"] == "image/png"
    assert "no-store" in source.headers["cache-control"]
    with Image.open(BytesIO(source.content)) as image:
        assert image.size == (300, 200) and image.getpixel((0, 0)) == (255, 0, 0)
        assert image.getextrema()[0][0] == 255  # Red and white, never the blue lower region.
    accept_text = {"Accept": "text/plain"}
    text = h.as_user("emma").get(path, headers=accept_text)
    assert text.status_code == 200 and text.headers["content-type"].startswith("text/plain")
    assert text.text == "1/3 vai 1/4? Sivu 42"
    assert text.headers["x-school-printed"] == "42" and "no-store" in text.headers["cache-control"]
    assert h.as_user("lee").get(path, headers=accept_text).status_code == 404
    assert h.as_user("alex").get(path, headers=accept_text).status_code == 403
    excluded = path.replace(ref.page_id, book.pages[1].page_id)
    assert h.as_user("emma").get(excluded, headers=accept_text).status_code == 404
    assert h.as_user("lee").get(path).status_code == 404
    assert (
        h.as_user("emma").get(path.replace(ref.page_id, book.pages[1].page_id)).status_code == 404
    )
    assert h.as_user("emma").get(path + "&pages=42,43").status_code in (400, 422)
    assert (
        h.as_user("emma").get(f"/pages/{ref.page_id}/source?revision={ref.revision}").status_code
        == 403
    )
    with database.transaction() as db:
        books.edit(
            db,
            h.ids["alex"],
            ref.page_id,
            SchoolPageEdit(revision=ref.revision, content=ref.content),
        )
        with pytest.raises(SchoolError) as err:
            service.resolve_scope(db, h.ids["emma"], aid, 1)
        assert err.value.code == "ASSIGNMENT_SCOPE_CHANGED"
    assert h.as_user("emma").get(path).status_code == 409
    assert h.as_user("emma").get(path, headers=accept_text).status_code == 409
    assert h.as_user("emma").get("/me/today").json() == {"assignments": []}
    assert h.as_user("alex").get("/assignments/" + aid).json()["issues"]


def test_stale_preview_and_revoke_before_confirmation(family, book):
    h = family
    draft = create(h, book).json()
    checked = preview(h, draft).json()
    page = book.pages[0]
    with database.transaction() as db:
        updated = books.edit(
            db,
            h.ids["alex"],
            page.page_id,
            SchoolPageEdit(revision=page.revision, content=page.content),
        )
        books.verify(db, h.ids["alex"], page.page_id, updated.revision)
    assert confirm(h, checked).status_code == 409
    assert h.as_user("emma").get("/me/today").json() == {"assignments": []}
    assert (
        h.as_user("admin")
        .put(f"/admin/links/{h.ids['alex']}/{h.ids['emma']}", json={"permissions": []})
        .is_success
    )
    denied = confirm(h, checked)
    assert denied.status_code in {403, 404} and "Matematiikka" not in denied.text


def test_narrow_selection_preserves_time_and_stable_objectives(family, book, monkeypatch):
    h = family
    instant = [datetime(2027, 1, 8, 21, 59, tzinfo=timezone.utc)]
    monkeypatch.setattr(database, "now", lambda: instant[0])
    item = published(h, book, plan(42, 49))
    aid = item["assignment_id"]
    old = f"/assignments/{aid}/pages/{book.pages[3].page_id}/source?scope_version=1"
    pulse = f"/assignments/{aid}/heartbeat"
    active = {"device_id": "tablet", "scope_version": 1, "active": True}
    learner = h.as_user("emma")
    obj = learner.get("/me/assignments/" + aid).json()["objectives"]
    assert learner.get(old).is_success
    accept_text = {"Accept": "text/plain"}
    text = learner.get(old, headers=accept_text)
    assert text.text == "1/3 vai 1/4? Sivu 45\n\nSalainen osa 45"
    assert learner.post(pulse, json=active).json()["used_seconds"] == 0
    instant[0] += timedelta(seconds=30)
    assert learner.post(pulse, json=active).json()["used_seconds"] == 30
    assert not preview(h, item, {"whole": True}).json()["preview_id"]
    partial = preview(h, item, plan()["selection"]).json()
    assert len(partial["references"]) == 2 and partial["preview_id"]
    assert h.as_user("emma").get(old).is_success
    saved = confirm(h, partial, action="narrow")
    assert saved.is_success, saved.text
    assert saved.json()["scope_version"] == 2
    assert confirm(h, partial, action="narrow").json() == saved.json()
    assert preview(h, item, plan()["selection"]).status_code == 409
    learner = h.as_user("emma")
    assert learner.get(old, headers=accept_text).status_code == 409
    assert (
        learner.get(
            old.replace("scope_version=1", "scope_version=2"), headers=accept_text
        ).status_code
        == 404
    )
    assert learner.get(old).status_code == 409
    assert learner.get(old.replace("scope_version=1", "scope_version=2")).status_code == 404
    assert learner.post(pulse, json=active).status_code == 409
    current = learner.get("/me/assignments/" + aid).json()
    assert (
        current["objectives"] == obj
        and not current["overdue"]
        and current["balance"]["used_seconds"] == 30
    )
    instant[0] += timedelta(seconds=35)
    latest = learner.get("/me/assignments/" + aid).json()
    assert latest["overdue"] and latest["balance"]["used_seconds"] == 0
    assert latest["references"] == current["references"]


def test_one_confirmed_assignment_cannot_be_broadened_after_publication(family, book):
    h = family
    config = plan()
    config["goals"].append({"concept": "equivalence", "goal": OTHER})
    item = published(h, book, config)
    aid = item["assignment_id"]
    assert len(h.as_user("emma").get("/me/assignments/" + aid).json()["objectives"]) == 2
    assert not preview(h, item, {"pages": [42, 44]}).json()["preview_id"]
    assert not preview(h, item, {"regions": [top(book.pages[0])]}).json()["preview_id"]
    assert (
        h.as_user("alex")
        .put("/assignments/" + aid, json={"version": item["version"], "plan": plan(42, 49)})
        .status_code
        == 409
    )


@pytest.mark.parametrize("mode", ["strict", "flexible", "limited"])
def test_real_heartbeat_and_publication_follow_all_daily_rules(family, book, monkeypatch, mode):
    from deeptutor.school_learning.domain import learning_time

    h = family
    now = [datetime(2027, 1, 7, 10, 0, tzinfo=timezone.utc)]
    monkeypatch.setattr(database, "now", lambda: now[0])
    item = published(h, book, plan(mode=mode))
    aid = item["assignment_id"]
    path = "/assignments/" + aid
    pulse = {"scope_version": 1, "device_id": "tablet", "active": True}
    client = h.as_user("emma")
    assert client.post(path + "/heartbeat", json=pulse | {"seconds": -100}).status_code == 422
    for _ in range(21):
        current = client.post(path + "/heartbeat", json=pulse)
        assert current.is_success, current.text
        now[0] += timedelta(seconds=45)
    assert current.json()["remaining_seconds"] == 0 and current.json()["stopped"]
    assert client.get(path + "/time?scope_version=1").json() == current.json()
    with database.transaction(write=False) as db:
        with pytest.raises(SchoolError):
            learning_time.require_practice(db, h.ids["emma"], aid)
    action = client.post(path + "/continue", json={"scope_version": 1})
    if mode == "strict":
        assert action.status_code == 403
    else:
        assert action.is_success
        assert action.json()["remaining_seconds"] == (300 if mode == "limited" else None)
        for _ in range(11):
            result = client.post(path + "/heartbeat", json=pulse | {"device_id": "laptop"}).json()
            now[0] += timedelta(seconds=30)
        assert result["used_seconds"] == 1200
        assert result["stopped"] == (mode == "limited")


def test_publisher_relationship_replacement_blocks_dependent_reads(family, book):
    h = family
    item = published(h, book)
    aid = item["assignment_id"]
    link = f"/admin/links/{h.ids['alex']}/{h.ids['emma']}"
    assert h.as_user("admin").put(link, json={"permissions": []}).is_success
    assert h.as_user("admin").put(link, json={"permissions": ["assign_materials"]}).is_success
    assert h.as_user("emma").get("/me/assignments/" + aid).status_code == 409
    assert h.as_user("emma").get("/me/today").json() == {"assignments": []}
    assert (
        h.as_user("alex").get("/assignments/" + aid).json()["issues"][0]["code"] == "access_changed"
    )


def test_whole_book_publication_is_frozen_and_a_damaged_neighbour_cannot_escape(
    family, book, monkeypatch
):
    from deeptutor.school_learning.contracts.textbooks import SchoolBatchItem
    from deeptutor.school_learning.jobs.imports import run_import
    from deeptutor.school_learning.storage import textbooks as store
    from tests.school_learning.assignment_fixtures import two_sections

    h = family
    item = published(h, book, plan() | {"selection": {"whole": True}})
    aid = item["assignment_id"]
    owner = h.ids["alex"]
    job = books.upload(
        owner,
        book.book.book_id,
        SchoolBatchItem(batch_id="additional", item_id="new", position=0),
        two_sections(50),
    )
    run_import(job.import_id)
    with database.transaction() as db:
        last = books.review(db, owner, book.book.book_id).pages[-1]
        content = book.pages[0].content.model_copy(update={"printed": 50})
        changed = books.edit(
            db, owner, last.page_id, SchoolPageEdit(revision=last.revision, content=content)
        )
        books.verify(db, owner, last.page_id, changed.revision)
        row = store.get_page(db, last.page_id)
        # A corrupt excluded page is outside the material loaded by the resolver.
        db.execute("UPDATE school_pages SET content='{}' WHERE page_id=?", (last.page_id,))
        scope = service.resolve_scope(db, h.ids["emma"], aid, 1)
        assert {s.printed for s in scope.sources} == set(range(42, 50))
        assert not any(s.page_id == row["page_id"] for s in scope.sources)


def test_current_approval_must_still_have_nonoverlapping_regions_and_private_image(family, book):
    from deeptutor.school_learning.storage import textbooks as store

    h = family
    ref = book.pages[0]
    item = published(h, book, plan() | {"selection": {"regions": [top(ref)]}})
    aid = item["assignment_id"]
    with database.transaction() as db:
        row = store.get_page(db, ref.page_id)
        corrupted = ref.content.model_copy(deep=True)
        corrupted.regions[0].box = (0, 0, 1000, 1000)
        db.execute(
            "UPDATE school_pages SET content=? WHERE page_id=?",
            (corrupted.model_dump_json(), ref.page_id),
        )
        with pytest.raises(SchoolError):
            service.resolve_scope(db, h.ids["emma"], aid, 1)
        db.execute(
            "UPDATE school_pages SET content=? WHERE page_id=?", (row["content"], ref.page_id)
        )
        service.resolve_scope(db, h.ids["emma"], aid, 1)
        (store.material_dir(h.ids["emma"]) / row["image_key"]).write_bytes(b"damaged")
        with pytest.raises(SchoolError):
            service.resolve_scope(db, h.ids["emma"], aid, 1)


def test_pdf_offset_and_current_original_are_identical(family, monkeypatch):
    from deeptutor.school_learning.contracts.textbooks import SchoolBatchItem, SchoolBookInput
    from deeptutor.school_learning.ingestion import documents
    from deeptutor.school_learning.jobs import imports
    from tests.school_learning.test_book_recognition import fixture_pdf

    h = family
    owner = h.ids["alex"]
    monkeypatch.setattr(
        imports, "run_in_isolated_process_sync", lambda _, *args, **kwargs: documents.render(*args)
    )
    with database.transaction() as db:
        created = books.create(
            db,
            owner,
            SchoolBookInput(
                title="Matematiikka 4", grade=4, subject="mathematics", student_id=h.ids["emma"]
            ),
        )
    job = books.upload(
        owner,
        created.book_id,
        SchoolBatchItem(batch_id="pdf", item_id="book", position=0),
        BytesIO(fixture_pdf()),
    )
    imports.run_import(job.import_id)
    with database.transaction() as db:
        target = books.review(db, owner, created.book_id).pages[4]
        assert target.locator == 5 and target.content.printed == 42
        target.content.regions[0].concepts = ["unit_comparison"]
        corrected = books.edit(
            db,
            owner,
            target.page_id,
            SchoolPageEdit(revision=target.revision, content=target.content),
        )
        verified = books.verify(db, owner, target.page_id, corrected.revision)
        book = books.review(db, owner, created.book_id)
        expected = books.source(db, owner, target.page_id, verified.revision)
    item = published(h, book, plan(42, 42))
    path = f"/assignments/{item['assignment_id']}/pages/{target.page_id}/source?scope_version=1"
    result = h.as_user("emma").get(path)
    assert result.headers["x-school-printed"] == "42" and not result.content.startswith(b"%PDF")
    with Image.open(BytesIO(result.content)) as actual, Image.open(BytesIO(expected)) as original:
        assert actual.size == original.size and actual.tobytes() == original.tobytes()


def test_expired_time_and_reviews_removed_without_dropping_the_assignment(
    family, book, monkeypatch
):
    from deeptutor.school_learning.assignments import retire

    h = family
    now = [datetime(2027, 1, 7, 10, 0, tzinfo=timezone.utc)]
    monkeypatch.setattr(database, "now", lambda: now[0])
    item = published(h, book, plan(42, 49))
    aid = item["assignment_id"]
    pulse = {"device_id": "tablet", "active": True, "scope_version": 1}
    client = h.as_user("emma")
    assert client.post(f"/assignments/{aid}/heartbeat", json=pulse).is_success
    now[0] += timedelta(seconds=15)
    assert client.post(f"/assignments/{aid}/heartbeat", json=pulse).is_success
    pending = preview(h, item, plan()["selection"]).json()
    now[0] += timedelta(days=5)
    with database.transaction() as db:
        retire(db, h.ids["emma"], now[0] - timedelta(days=1))
        for table in (
            "school_activity_devices",
            "school_activity_clock",
            "school_activity_days",
            "school_assignment_previews",
        ):
            assert not db.execute(f"SELECT 1 FROM {table} WHERE assignment_id=?", (aid,)).fetchall()
        assert service.resolve_scope(db, h.ids["emma"], aid, 1)
    assert confirm(h, pending, action="narrow").status_code == 409


def test_narrow_remains_available_after_english_is_disabled(family, book):
    h = family
    item = published(h, book, plan(42, 49))
    stale = preview(h, create(h, book).json()).json()
    path = f"/students/{h.ids['emma']}/preferences"
    parent = h.as_user("alex")
    settings = parent.get(path).json() | {"english": False}
    assert parent.put(path, json=settings).is_success
    assert confirm(h, stale).status_code == 409
    ready = preview(h, item, plan()["selection"]).json()
    assert ready["preview_id"] and ready["plan"]["english"] is False
    saved = confirm(h, ready, action="narrow")
    assert saved.is_success and saved.json()["plan"]["english"] is False
    assert h.as_user("emma").get("/me/today").json()["assignments"][0]["english"] is False


def test_expired_review_cannot_publish_before_maintenance(family, book, monkeypatch):
    from deeptutor.school_learning import security

    h = family
    now = [database.now()]
    monkeypatch.setattr(database, "now", lambda: now[0])
    draft = create(h, book).json()
    previewed = preview(h, draft).json()
    with database.transaction(write=False) as db:
        retention = security.settings(db, h.ids["emma"]).retention_days
    now[0] += timedelta(days=retention)
    assert confirm(h, previewed).status_code == 409
    assert confirm(h, preview(h, draft).json()).is_success


def test_two_editors_and_cached_consumers_cannot_restore_an_old_scope(family, book):
    h = family
    item = published(h, book, plan(42, 49))
    aid = item["assignment_id"]
    link = f"/admin/links/{h.ids['kim']}/{h.ids['emma']}"
    assert h.as_user("admin").put(link, json={"permissions": ["assign_materials"]}).is_success
    alex = preview(h, item, plan()["selection"]).json()
    kim = preview(h, item, plan(42, 45)["selection"], owner="kim").json()
    assert kim["preview_id"] and alex["preview_id"]
    cached_page = book.pages[3]
    assert confirm(h, alex, action="narrow").is_success
    assert confirm(h, kim, owner="kim", action="narrow").status_code == 409
    assert len(h.as_user("kim").get("/assignments/" + aid).json()["references"]) == 2
    assert h.as_user("admin").put(link, json={"permissions": []}).is_success
    denied = confirm(h, kim, owner="kim", action="narrow")
    assert denied.status_code == 404 and "Matematiikka" not in denied.text
    with database.transaction(write=False) as db:
        with pytest.raises(SchoolError) as err:
            service.resolve_scope(db, h.ids["emma"], aid, 1)
        assert err.value.code == "ASSIGNMENT_SCOPE_CHANGED"
        current = service.resolve_scope(db, h.ids["emma"], aid, 2)
        assert {s.printed for s in current.sources} == {42, 43}
        assert all(s.page_id != cached_page.page_id for s in current.sources)
