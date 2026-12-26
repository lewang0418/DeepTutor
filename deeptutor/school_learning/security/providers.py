"""Resolve a single approved provider again immediately before dispatch."""

from __future__ import annotations

import hashlib
import hmac
from ipaddress import ip_address
from sqlite3 import Connection
from typing import TYPE_CHECKING, get_args
from urllib.parse import urlsplit

from deeptutor.multi_user import paths
from deeptutor.school_learning.contracts.family import ProcessingChoice, ProcessingNotice, Purpose
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import audit, require_parent
from deeptutor.school_learning.storage.database import school_root, transaction

if TYPE_CHECKING:
    from deeptutor.services.llm.config import LLMConfig

RIGHT = "manage_external_processing"


def configured(purpose: str) -> LLMConfig | None:
    from deeptutor.services.llm.config import LLMConfig
    from deeptutor.services.llm.exceptions import LLMConfigError

    try:
        if purpose == "recognition":
            from deeptutor.services.config.runtime_settings import load_document_parsing_settings
            from deeptutor.services.llm.image_description import resolve_image_description_config

            selection = load_document_parsing_settings().get("image_description_model")
            return resolve_image_description_config(selection) if selection else None
        if purpose == "embeddings":
            from deeptutor.services.embedding.config import get_embedding_config

            service = get_embedding_config()
            return LLMConfig(
                model=service.model,
                api_key=service.api_key,
                base_url=service.base_url,
                effective_url=service.effective_url,
                binding=service.binding,
            )
        from deeptutor.services.config.provider_runtime import resolve_llm_runtime_config
        from deeptutor.services.model_selection.runtime import llm_config_from_resolved

        return llm_config_from_resolved(resolve_llm_runtime_config())
    except (ValueError, RuntimeError, LookupError, ImportError, OSError, LLMConfigError):
        # Missing integrations and credentials are disabled. Keep provider details server side.
        return None


def host(config: LLMConfig | None) -> str | None:
    if not config or not config.model:
        return None
    origins = set()
    for endpoint in (config.effective_url, config.base_url):
        if not endpoint:
            continue
        try:
            url = urlsplit(endpoint)
            if (
                not url.hostname
                or url.username
                or url.password
                or url.fragment
                or url.query
                or url.scheme not in {"https", "http"}
            ):
                return None
            try:
                local = ip_address(url.hostname).is_loopback
            except ValueError:
                local = url.hostname == "localhost"
            if url.scheme != "https" and not local:
                return None
            if not local and (
                not config.api_key or config.api_key in ("no-key", "sk-no-key-required")
            ):
                return None
            origins.add((url.scheme, url.hostname, url.port))
        except ValueError:
            return None
    return next(iter(origins))[1] if len(origins) == 1 else None


def _binding(config: LLMConfig, purpose: str) -> str:
    # Provider settings are replaced atomically. File identity catches A → B → A
    # edits even when no requests were made while B was active. Never read credentials.
    files = ["model_catalog"]
    if purpose == "recognition":
        files.append("document_parsing")
    revisions: list[tuple[int, int] | None] = []
    for name in files:
        try:
            item = paths.get_admin_path_service().get_settings_file(name).stat()
            revisions.append((item.st_ino, item.st_mtime_ns))
        except FileNotFoundError:
            revisions.append(None)
        except OSError:
            raise SchoolError("PROVIDER_UNAVAILABLE", 503) from None
    target = (
        config.effective_url,
        config.base_url,
        config.binding,
        config.model,
        config.api_version,
    )
    return hashlib.sha256(repr((target, revisions)).encode()).hexdigest()


def _notice_token(db: Connection, actor: str, student_id: str, purpose: str, binding: str) -> str:
    # Bind the reviewed provider to the current household decision. The random
    # installation identifier and the underlying model details stay server-side.
    row = db.execute(
        """SELECT instance_id, relationship_id, revision FROM school_installation
        CROSS JOIN school_links JOIN school_students USING(student_id)
        WHERE parent_id=? AND student_id=?""",
        (actor, student_id),
    ).fetchone()
    payload = (actor, student_id, row["relationship_id"], row["revision"], purpose, binding)
    return hmac.new(row["instance_id"].encode(), repr(payload).encode(), "sha256").hexdigest()


def _granted(db: Connection, student_id: str, purpose: str, binding: str | None) -> bool:
    row = db.execute(
        """SELECT c.parent_id,c.binding FROM school_consents c
        JOIN school_links l USING(student_id,parent_id,relationship_id)
        WHERE student_id=? AND purpose=?""",
        (student_id, purpose),
    ).fetchone()
    if not row:
        return False
    if row["binding"] != binding:
        # Only the notices and import worker own writable transactions.
        # Read-only checks still deny a missing or changed provider.
        if not db.execute("PRAGMA query_only").fetchone()[0]:
            db.execute(
                "DELETE FROM school_consents WHERE student_id=? AND purpose=?",
                (student_id, purpose),
            )
            audit(db, "system", student_id, "invalidate:" + purpose)
        return False
    try:
        require_parent(db, row["parent_id"], student_id, RIGHT)
    except SchoolError:
        return False
    return True


def authorized_config(db: Connection, student_id: str, purpose: str) -> LLMConfig:
    if (school_root() / "quarantine").exists() or purpose not in get_args(Purpose):
        raise SchoolError("PROCESSING_DENIED")
    consent = db.execute(
        "SELECT 1 FROM school_consents WHERE student_id=? AND purpose=?", (student_id, purpose)
    ).fetchone()
    if not consent:
        raise SchoolError("PROCESSING_DENIED")
    config = configured(purpose)
    if not config or not host(config):
        _granted(db, student_id, purpose, None)
        raise SchoolError("PROVIDER_UNAVAILABLE", 503)
    if not _granted(db, student_id, purpose, _binding(config, purpose)):
        raise SchoolError("PROCESSING_DENIED")
    return config


def notices(actor: str, student_id: str) -> list[ProcessingNotice]:
    with transaction() as db:
        require_parent(db, actor, student_id, RIGHT)
        result = []
        for purpose in get_args(Purpose):
            config = configured(purpose)
            provider = host(config)
            binding = _binding(config, purpose) if config and provider else None
            enabled = _granted(db, student_id, purpose, binding)
            categories = {
                "recognition": ["selected_page"],
                "embeddings": ["verified_text"],
                "evaluation": ["excerpt", "answer"],
            }.get(purpose, ["excerpt"])
            result.append(
                ProcessingNotice(
                    purpose=purpose,
                    provider=provider,
                    categories=categories,
                    enabled=enabled,
                    approval_token=_notice_token(db, actor, student_id, purpose, binding)
                    if binding and not enabled
                    else None,
                )
            )
        return result


def decide(actor: str, student_id: str, choice: ProcessingChoice) -> ProcessingChoice:
    with transaction() as db:
        require_parent(db, actor, student_id, RIGHT)
        db.execute(
            "DELETE FROM school_consents WHERE student_id=? AND purpose=?",
            (student_id, choice.purpose),
        )
        if choice.enabled:
            config = configured(choice.purpose)
            if not config or not choice.provider or host(config) != choice.provider:
                raise SchoolError("PROVIDER_UNAVAILABLE", 503)
            binding = _binding(config, choice.purpose)
            expected = _notice_token(db, actor, student_id, choice.purpose, binding)
            if not choice.approval_token or not hmac.compare_digest(
                choice.approval_token, expected
            ):
                raise SchoolError("PROVIDER_NOTICE_CHANGED", 409)
            db.execute(
                """INSERT INTO school_consents(student_id,purpose,parent_id,relationship_id,binding)
                SELECT student_id,?,parent_id,relationship_id,? FROM school_links WHERE student_id=? AND parent_id=?""",
                (choice.purpose, binding, student_id, actor),
            )
        # An earlier browser tab must not reverse a later withdrawal.
        db.execute(
            "UPDATE school_students SET revision=revision+1 WHERE student_id=?", (student_id,)
        )
        audit(db, actor, student_id, ("enable:" if choice.enabled else "disable:") + choice.purpose)
    return choice
