"""Portable ownership records and recoverable local library updates."""

import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path

MANIFEST = ".brigid.json"
TRANSACTION = ".brigid-upgrade"


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def project_path(project: Path, name: str) -> Path:
    relative = Path(name)
    if relative.is_absolute() or not relative.parts or ".." in relative.parts or str(relative) != name:
        raise ValueError(f"Invalid managed path: {name}")
    path = project
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"Refusing to modify a symlink: {path}")
    return path


def read_manifest(project: Path, allowed: set[str]) -> dict | None:
    path = project_path(project, MANIFEST)
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Unsupported Brigid manifest schema; no files were changed.")
    if not isinstance(data.get("mode"), str) or data["mode"] not in {"linked", "standalone"} or not isinstance(data.get("class"), str):
        raise ValueError("Invalid Brigid manifest project metadata.")
    files = data.get("managed_files")
    if not isinstance(files, dict):
        raise ValueError("Invalid Brigid manifest file list.")
    for name, value in files.items():
        if not library_path(name, allowed) or not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
            raise ValueError(f"Invalid or unsupported managed file in manifest: {name}")
        project_path(project, name)
    return data


def library_path(name: str, current: set[str]) -> bool:
    """Accept retired assets in manifests without making them update targets."""
    path = Path(name)
    return (name in current or
            (len(path.parts) == 2 and path.parts[0] == "assets") or
            (len(path.parts) == 1 and path.suffix.lower() in {".ttf", ".otf"}))


def encode_manifest(data: dict) -> bytes:
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")


def atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else None
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".brigid-write-") as tmp:
        replacement = Path(tmp) / "replacement"
        # Normal creation obeys umask; replacing an existing file retains its mode.
        with replacement.open("xb") as stream:
            if mode is not None:
                os.fchmod(stream.fileno(), mode)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(replacement, path)


def update_files(project: Path, changes: dict[str, bytes], allowed: set[str], *,
                 expected: dict[str, str | None]) -> None:
    """Pre-stage backups and replacements; retain recovery data on interruption."""
    transaction = project_path(project, TRANSACTION)
    if transaction.exists():
        raise ValueError("An interrupted upgrade exists. Run upgrade --rollback before retrying.")
    captured = {}
    for name, before in expected.items():
        if name not in allowed | {MANIFEST}:
            raise ValueError(f"Unsupported preflight path: {name}")
        path = project_path(project, name)
        content = path.read_bytes() if path.is_file() else None
        if (digest(content) if content is not None else None) != before:
            raise ValueError(f"File changed after upgrade preflight: {name}; no files were replaced.")
        captured[name] = content
    journal = {}
    for name, content in changes.items():
        if name not in allowed | {MANIFEST}:
            raise ValueError(f"Unsupported update path: {name}")
        path = project_path(project, name)
        if path.exists() and not path.is_file():
            raise ValueError(f"Managed file is not a regular file: {path}")
        if name not in captured:
            raise ValueError(f"Update has no preflight baseline: {name}")
        old = captured[name]
        journal[name] = {"before": digest(old) if old is not None else None, "after": digest(content)}
    transaction.mkdir()
    try:
        for name, content in changes.items():
            if captured[name] is not None:
                backup = transaction / "before" / name
                backup.parent.mkdir(parents=True, exist_ok=True)
                backup.write_bytes(captured[name])
            staged = transaction / "after" / name
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(content)
        atomic_write(transaction / "journal.json", encode_manifest(journal))
        # A journal marks the point after which rollback is possible.
    except BaseException:
        shutil.rmtree(transaction)
        raise
    try:
        for name in changes:
            path = project_path(project, name)
            current = path.read_bytes() if path.exists() else None
            if (digest(current) if current is not None else None) != journal[name]["before"]:
                raise ValueError(f"File changed during upgrade: {name}; recovery data retained.")
            atomic_write(path, changes[name])
    except (OSError, ValueError):
        rollback(project, allowed)
        raise
    shutil.rmtree(transaction)


def rollback(project: Path, allowed: set[str]) -> None:
    transaction = project_path(project, TRANSACTION)
    if not transaction.is_dir():
        raise ValueError("No interrupted upgrade to roll back.")
    journal_path = project_path(project, f"{TRANSACTION}/journal.json")
    if not journal_path.is_file():
        raise ValueError("Incomplete recovery journal; preserve the recovery directory for manual inspection.")
    journal = json.loads(journal_path.read_text(encoding="utf-8"))
    if not isinstance(journal, dict) or not journal:
        raise ValueError("Invalid recovery journal.")
    restored = {}
    for name, entry in journal.items():
        if (name != MANIFEST and not library_path(name, allowed)) or not isinstance(entry, dict):
            raise ValueError(f"Invalid recovery path: {name}")
        before, after = entry.get("before"), entry.get("after")
        if not isinstance(after, str) or not re.fullmatch(r"[a-f0-9]{64}", after):
            raise ValueError("Invalid recovery digest.")
        if before is not None and (not isinstance(before, str) or not re.fullmatch(r"[a-f0-9]{64}", before)):
            raise ValueError("Invalid recovery digest.")
        path = project_path(project, name)
        current = digest(path.read_bytes()) if path.exists() else None
        if current not in {before, after}:
            raise ValueError(f"Cannot roll back newer local edits to {name}; recovery data retained.")
        if before is not None:
            backup = project_path(project, f"{TRANSACTION}/before/{name}").read_bytes()
            if digest(backup) != before:
                raise ValueError(f"Recovery backup does not match its digest: {name}")
            restored[name] = backup
        else:
            restored[name] = None
    for name, content in restored.items():
        path = project_path(project, name)
        if content is None:
            path.unlink(missing_ok=True)
        else:
            atomic_write(path, content)
    shutil.rmtree(transaction)
