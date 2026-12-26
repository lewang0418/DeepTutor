"""TS09: reopen two real, identically named workspaces across an offline school upgrade."""

from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3

from cryptography.fernet import Fernet
import pytest

from deeptutor.book.models import Block, BlockStatus, BlockType, Book, Page, PageStatus
from deeptutor.book.storage import BookStorage
from deeptutor.knowledge import manager
from deeptutor.learning import policy, storage
from deeptutor.learning.models import (
    KnowledgePoint,
    KnowledgeType,
    LearnerMasteryOverride,
    LearningModule,
    LearningProgress,
    QuizAttempt,
)
from deeptutor.multi_user import guardians, identity, paths
from deeptutor.multi_user.models import CurrentUser
from deeptutor.school_learning.recovery import backup, capture, restore
from deeptutor.school_learning.security import providers
from deeptutor.school_learning.storage import database
from deeptutor.services.practice.storage import PracticeStore
from deeptutor.services.session.sqlite_store import SQLiteSessionStore
from deeptutor.services.workspace import ContentWorkspaceService, WorkspaceError
from deeptutor.services.workspace.context import workspace_context


def _user(name: str, user_id: str) -> CurrentUser:
    record = identity.get_user_by_id(user_id)
    assert record and record[0] == name and record[1]["preset"] == "learner"
    return CurrentUser(user_id, name, "user", paths.scope_for_user(user_id, is_admin=False))


def _knowledge() -> manager.KnowledgeBaseManager:
    return manager.KnowledgeBaseManager(paths.get_current_path_service().get_knowledge_bases_root())


async def _seed(user: CurrentUser) -> str:
    prompt = f"{user.username} – Kumpi on suurempi, ¼ vai ⅓?"
    with paths.user_context(user, prepare_paths=True):
        service = ContentWorkspaceService()
        if user.username == "emma":
            root = paths.get_account_path_service().get_workspace_dir()
            service.migrate_root(str(root / "Schoolspaces"))
        item = service.create_workspace("Grade 4", instructions="Murtoluvut")
        workspace_id = item["workspace_id"]
        with workspace_context(workspace_id):
            kb = _knowledge()
            raw = kb.base_dir / "fractions" / "raw"
            raw.mkdir(parents=True)
            (raw / "p42.md").write_text(prompt, encoding="utf-8")
            kb.register_knowledge_base("fractions", description=prompt)

            books = BookStorage()
            books.save_book(
                Book(
                    id="math4",
                    title=prompt,
                    language="fi",
                    page_count=1,
                    knowledge_bases=["fractions"],
                )
            )
            block = Block(
                type=BlockType.TEXT, status=BlockStatus.READY, payload={"markdown": prompt}
            )
            books.save_page(
                Page(
                    id="p42", book_id="math4", title=prompt, status=PageStatus.READY, blocks=[block]
                )
            )

            sessions = SQLiteSessionStore()
            await sessions.create_session(title=prompt, session_id="study")
            await sessions.update_session_preferences("study", {"workspace_id": workspace_id})
            await sessions.add_message("study", "user", prompt)
            await sessions.upsert_notebook_entries(
                "study",
                [
                    {
                        "question_id": "q1",
                        "question": prompt,
                        "question_type": "single_choice",
                        "options": {"A": "1/4", "B": "1/3"},
                        "correct_answer": "B",
                        "user_answer": "A",
                        "is_correct": False,
                    }
                ],
            )
            entry = await sessions.find_notebook_entry("study", "q1")
            assert entry
            PracticeStore(sessions.db_path).review(entry["id"], "first_review", 0, "good", "B")

            points = [
                KnowledgePoint(id=key, name=key, type=KnowledgeType.MEMORY, module_id="m")
                for key in ("assessed", "reported")
            ]
            learning = storage.LearningStore()
            learning.save(
                LearningProgress(
                    book_id="math4",
                    modules=[LearningModule(id="m", name=prompt, order=1, knowledge_points=points)],
                    mastery_levels={"assessed": 0.95, "reported": 0.2},
                    quiz_attempts=[
                        QuizAttempt(
                            question_id="q1",
                            knowledge_point_id="assessed",
                            module_id="m",
                            is_correct=True,
                            user_answer="B",
                        )
                    ],
                    learner_mastery_overrides={
                        "reported": LearnerMasteryOverride(
                            knowledge_point_id="reported", note=prompt
                        )
                    },
                )
            )
            learning.bind_session("math4", "study")
    return workspace_id


async def _read(name: str, workspace_id: str):
    with workspace_context(workspace_id) as scope:
        assert scope.content_root.is_relative_to(scope.account_root)
        books = BookStorage()
        assert books.list_book_ids() == ["math4"]
        book = books.load_book("math4")
        page = books.load_page("math4", "p42")
        assert book and page and book.knowledge_bases == ["fractions"]
        kb = _knowledge()
        source = (kb.get_raw_path("fractions") / "p42.md").read_text(encoding="utf-8")
        assert source == page.blocks[0].payload["markdown"] == book.title
        assert source.startswith(name + " – ")
        assert kb.list_knowledge_bases() == ["fractions"]
        registration = kb.get_kb_entry("fractions")
        assert registration and registration["description"] == source
        sessions = SQLiteSessionStore()
        assert (await sessions.list_notebook_entries())["total"] == 1
        assert len(await sessions.list_sessions(workspace_id=workspace_id)) == 1
        session = await sessions.get_session_with_messages("study")
        assert session and session["messages"][0]["content"] == source
        entry = await sessions.find_notebook_entry("study", "q1")
        assert entry and entry["user_answer"] == "A" and entry["question"] == source
        practice = PracticeStore(sessions.db_path).state(entry["id"])
        assert practice["review_count"] == 1
        learning = storage.LearningStore()
        assert learning.list_all() == ["math4"]
        assert learning.list_session_ids("math4") == ["study"]
        assert learning.path_id_for_session("study") == "math4"
        assert len(learning.list_topic_snapshots()) == 1
        progress = learning.load("math4")
        assert progress and progress.modules[0].name == source
        assert [q.question_id for q in progress.quiz_attempts] == ["q1"]
        assert progress.learner_mastery_overrides["reported"].note == source
        assert [
            policy.mastery_source(progress, p) for p in progress.modules[0].knowledge_points
        ] == ["system", "learner"]
        return book, page, registration, session, entry, practice, progress


async def _restart(
    data: Path, ids: dict[str, str], workspaces: dict[str, str], schema, monkeypatch
):
    # Recreate account paths and stores so a cached service cannot read the original home.
    with monkeypatch.context() as mount:
        mount.setattr(paths, "_path_services", {})
        mount.setattr(paths, "USERS_ROOT", data / "users")
        mount.setattr(storage, "_initialized_db_paths", set())
        mount.setattr(paths, "SYSTEM_ROOT", data / "system")
        mount.setattr(identity, "USERS_FILE", data / "system/auth/users.json")
        mount.setattr(guardians, "GUARDIANS_FILE", data / "system/guardians.json")
        mount.setattr(database, "migrations", lambda: schema)
        with database.transaction(write=False) as db:
            assert db.execute("PRAGMA user_version").fetchone()[0] == schema[-1][0]
        result = {}
        for name, workspace_id in workspaces.items():
            user = _user(name, ids[name])
            assert guardians.guardian_can_access(ids["alex"], user.id, "view_reports")
            assert not guardians.guardian_can_access(ids["kim"], user.id, "view_reports")
            with paths.user_context(user, prepare_paths=True):
                service = ContentWorkspaceService()
                catalog = service.describe_catalog()
                assert Path(catalog["root"]).is_relative_to(user.scope.root)
                rows = catalog["workspaces"]
                assert len({r["workspace_id"] for r in rows}) == len(rows) == 3
                for row in rows:
                    row["path"] = Path(row["path"]).relative_to(user.scope.root)
                other = next(w for w in workspaces.values() if w != workspace_id)
                with pytest.raises(WorkspaceError):
                    service.binding_by_id(other)
                result[user.id] = (rows, await _read(name, workspace_id))
        return result


def _checksums(data: Path, *, after_open: bool = False) -> dict[Path, str]:
    # The catalog contains rebased absolute paths, checked through the host API instead.
    files = [data / "system/auth/users.json", data / "system/guardians.json"]
    files.extend(
        p for p in (data / "users").rglob("*") if p.is_file() and p.name != "workspaces.sqlite3"
    )
    hashes = {}
    for path in files:
        # Startup can update SQLite change counters. Compare every schema and data
        # row after reopening, and require byte-for-byte copies before startup.
        if after_open and path.suffix in {".db", ".sqlite3"}:
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
                content = "\n".join(db.iterdump()).encode()
        else:
            content = path.read_bytes()
        hashes[path.relative_to(data)] = sha256(content).hexdigest()
    return hashes


@pytest.mark.asyncio
async def test_host_records_survive_upgrade_restarts_and_rollback(household, tmp_path, monkeypatch):
    monkeypatch.delenv("DEEPTUTOR_WORKSPACE_ROOT", raising=False)
    monkeypatch.delenv("DEEPTUTOR_WORKSPACE_ALLOWED_ROOTS", raising=False)
    monkeypatch.setattr(manager, "_get_embedding_fingerprint", lambda: None)
    monkeypatch.setattr(providers, "configured", lambda *_: pytest.fail("unexpected provider"))
    ids = household.ids
    data = paths.SYSTEM_ROOT.parent
    monkeypatch.setattr(paths, "USERS_ROOT", data / "users")
    monkeypatch.setattr(paths, "_path_services", {})
    monkeypatch.setattr(storage, "_initialized_db_paths", set())
    workspaces = {}
    for name in ("emma", "lee"):
        guardians.authorize_guardian(ids["alex"], ids[name], ["view_reports"])
        workspaces[name] = await _seed(_user(name, ids[name]))
    # The source and rollback run the family schema. Only the candidate migrates.
    scripts = database.migrations()
    with monkeypatch.context() as old:
        old.setattr(database, "migrations", lambda: scripts[:1])
        with database.transaction() as db:
            assert db.execute("PRAGMA user_version").fetchone()[0] == 1
    baseline = await _restart(data, ids, workspaces, scripts[:1], monkeypatch)
    hashes = _checksums(data)
    logical = _checksums(data, after_open=True)
    key = Fernet.generate_key()
    archive, state = tmp_path / "snapshot", tmp_path / "authority"
    assert backup(data, archive, key, [], kind="upgrade").workspaces == 6
    receipt = capture(data, state, key)
    candidate, rollback = tmp_path / "candidate", tmp_path / "rollback"
    report = restore(archive, candidate, key, state, receipt, upgrade=True)
    assert report.version == scripts[-1][0] > 1
    with monkeypatch.context() as old:
        old.setattr(database, "migrations", lambda: scripts[:1])
        assert restore(archive, rollback, key, state, receipt).version == 1
    for home, schema in (
        (data, scripts[:1]),
        (candidate / "data", scripts),
        (rollback / "data", scripts[:1]),
    ):
        assert _checksums(home) == hashes
        for _ in range(2):
            assert await _restart(home, ids, workspaces, schema, monkeypatch) == baseline
            assert _checksums(home, after_open=True) == logical
