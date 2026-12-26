"""Fernet-authenticated inventory and bounded file chunks. Never extract ZIP paths."""

from collections.abc import Iterator
from contextlib import contextmanager, nullcontext
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
from typing import BinaryIO
from zipfile import ZIP_STORED, ZipFile

from cryptography.fernet import Fernet

from .inventory import check, entries, inventory

CHUNK = 1024 * 1024


@contextmanager
def private_output(path: Path) -> Iterator[BinaryIO]:
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
        yield stream
        stream.flush()
        os.fsync(stream.fileno())


def write(roots: dict[str, Path], output: Path, cipher: Fernet, header: dict) -> None:
    check(
        all(not output.resolve().is_relative_to(path) for path in roots.values()),
        "Keep backup outside source roots",
    )
    files: dict[str, str | None] = {}
    sizes = {}
    with private_output(output) as writer, ZipFile(writer, "w") as archive:
        sequence = 0
        for name, path in entries(roots):
            if path.is_dir():
                files[name] = None
                continue
            digest = hashlib.sha256()
            count = 0
            with path.open("rb") as stream:
                while data := stream.read(CHUNK):
                    digest.update(data)
                    archive.writestr(str(sequence), cipher.encrypt(data))
                    sequence += 1
                    count += 1
            files[name] = digest.hexdigest()
            sizes[name] = count
        check(files == inventory(roots), "Files changed while making the backup")
        header.update(files=files, chunks=sizes, roots={k: str(v) for k, v in roots.items()})
        archive.writestr("inventory", cipher.encrypt(json.dumps(header).encode()))
    # Verify ciphertext from disk instead of trusting the write path.
    check(read(output, cipher) == header)


def read(source: Path, cipher: Fernet, target: Path | None = None) -> dict:
    with ZipFile(source) as archive:
        check(all(info.compress_type == ZIP_STORED for info in archive.infolist()))
        header = json.loads(cipher.decrypt(archive.read("inventory")))
        check(header["format"] == "school-backup-1")
        sequence = 0
        for name, expected in header["files"].items():
            item = PurePosixPath(name)
            check(
                not item.is_absolute()
                and ".." not in item.parts
                and "\\" not in name
                and ":" not in name
            )
            check(any(item.is_relative_to(root) for root in header["roots"]))
            if target:
                destination = target.joinpath(*item.parts)
                check(destination.resolve().is_relative_to(target))
                if expected is None:
                    destination.mkdir(parents=True, mode=0o700, exist_ok=True)
                    continue
            if expected is None:
                continue
            digest = hashlib.sha256()
            with private_output(destination) if target else nullcontext() as output:
                for _ in range(header["chunks"][name]):
                    info = archive.getinfo(str(sequence))
                    check(info.file_size <= CHUNK * 2)
                    data = cipher.decrypt(archive.read(info))
                    digest.update(data)
                    if output:
                        output.write(data)
                    sequence += 1
            check(digest.hexdigest() == expected)
        check(len(archive.infolist()) == sequence + 1)
        if target:
            for root in header["roots"]:
                check((target / root).resolve().is_relative_to(target))
            restored = inventory({k: target / k for k in header["roots"]})
            restored.pop("data/system/school-learning/quarantine", None)
            # A pre-school runtime may not yet have either marker directory.
            for name in ("data/system/school-learning", "data/system"):
                if name not in header["files"] and restored.get(name) is None:
                    restored.pop(name, None)
            check(restored == header["files"], "Restored inventory does not match")
        return header
