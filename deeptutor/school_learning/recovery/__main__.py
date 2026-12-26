"""Run only with the household runtime, partners and other writers stopped."""

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import sqlite3

from cryptography.fernet import Fernet

from deeptutor.modules.lifecycle import environment_lease
from deeptutor.runtime.home import get_runtime_data_root

from . import RecoveryError, backup, capture, restore
from .archive import private_output
from .inventory import require_isolated


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--key-file", required=True, type=Path, help="Private key outside all backed up folders"
    )
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("keygen", help="Create a new key file without overwriting an existing key")
    save = actions.add_parser("backup", help="Create and independently verify an encrypted archive")
    save.add_argument("archive", type=Path)
    save.add_argument("--kind", choices=("daily", "weekly", "upgrade"), default="daily")
    save.add_argument("--days", type=int)
    save.add_argument("--workspace", action="append", default=[], type=Path)
    history = actions.add_parser(
        "policy", help="Seal the current restrictions and print the independent receipt"
    )
    history.add_argument("history", type=Path)
    check = actions.add_parser(
        "restore", help="Verify into a new isolated home and reapply current restrictions"
    )
    check.add_argument("archive", type=Path)
    check.add_argument("destination", type=Path)
    check.add_argument("--policy", type=Path, required=True)
    check.add_argument("--current-receipt", required=True)
    check.add_argument(
        "--upgrade", action="store_true", help="Migrate the isolated verified pre-upgrade copy"
    )
    args = parser.parse_args()
    key: Path = args.key_file
    data = get_runtime_data_root()
    if key.is_symlink() or any(
        key.resolve().is_relative_to(root.resolve())
        for root in [data, *getattr(args, "workspace", [])]
    ):
        parser.error("Use a private key file outside the protected folders")
    try:
        if args.action == "restore":
            require_isolated(args.destination, data)
        if args.action == "keygen":
            with private_output(key) as output:
                output.write(Fernet.generate_key())
            return
        if os.name != "nt" and key.stat().st_mode & 0o077:
            parser.error("Only the owner may access the key")
        secret = key.read_bytes().strip()
        with environment_lease(exclusive=True):
            if args.action == "policy":
                print(capture(data, args.history, secret))
                return
            if args.action == "backup":
                report = backup(
                    data, args.archive, secret, args.workspace, kind=args.kind, days=args.days
                )
            else:
                report = restore(
                    args.archive,
                    args.destination,
                    secret,
                    args.policy,
                    args.current_receipt,
                    upgrade=args.upgrade,
                )
        print(
            json.dumps(
                {
                    k: v
                    for k, v in asdict(report).items()
                    if args.action == "restore" or k in ("files", "workspaces", "expires")
                }
            )
        )
    except RecoveryError as exc:
        parser.error(str(exc))
    except (ValueError, OSError, sqlite3.Error, KeyError, TypeError):
        parser.error(
            "Could not verify offline recovery. Check permissions, all writers, the key and the inventory."
        )


if __name__ == "__main__":
    main()
