from __future__ import annotations

import fnmatch
import hashlib
import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Set, Optional, Iterable, Any


class SnapshotError(Exception):
    """Base exception for snapshot operations."""


class SnapshotLoadError(SnapshotError):
    """Raised when loading a snapshot fails."""


@dataclass
class FileRecord:
    path: str  # relative path
    sha256: str


@dataclass
class BuildSnapshot:
    root: str
    created_at: float  # timestamp
    files: List[FileRecord]

    def to_json(self) -> str:
        payload = {
            "root": self.root,
            "created_at": self.created_at,
            "files": [asdict(fr) for fr in self.files],
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))

    @staticmethod
    def from_json(raw: str) -> "BuildSnapshot":
        try:
            obj = json.loads(raw)
            # Basic schema validation
            if not all(k in obj for k in ("root", "created_at", "files")):
                 raise ValueError("Missing required fields in snapshot JSON")
            
            files = [FileRecord(**f) for f in obj.get("files", [])]
            return BuildSnapshot(root=obj["root"], created_at=obj["created_at"], files=files)
        except json.JSONDecodeError as e:
            raise SnapshotLoadError(f"Invalid JSON format: {e}") from e
        except (TypeError, ValueError) as e:
            raise SnapshotLoadError(f"Invalid snapshot schema: {e}") from e


DEFAULT_IGNORES = {".git", ".DS_Store", "__pycache__"}


def hash_file(path: Path) -> str:
    """Calculates the SHA256 hash of a file."""
    h = hashlib.sha256()
    try:
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
    except OSError as e:
        raise SnapshotError(f"Failed to hash file {path}: {e}") from e
    return h.hexdigest()


def create_snapshot(
    root: Path, 
    ignores: Optional[Iterable[str]] = None
) -> BuildSnapshot:
    """
    Creates a reproducible snapshot of a directory.

    Args:
        root: The root directory to snapshot.
        ignores: A list of filename patterns/parts to ignore. 
                 Defaults to DEFAULT_IGNORES if None.
    
    Returns:
        A BuildSnapshot object containing the file manifest.
    """
    root = root.resolve()
    if not root.exists():
        raise SnapshotError(f"Root directory does not exist: {root}")

    ignore_set = set(ignores) if ignores else DEFAULT_IGNORES
    records: List[FileRecord] = []
    
    # Walk safely
    try:
        for p in sorted(root.rglob("*")):
            if p.is_dir():
                continue
            
            # Check if any part of the path matches any ignore pattern
            # Using relative path parts ensures we check directory names and filenames
            rel_path = p.relative_to(root)
            if any(fnmatch.fnmatch(part, pattern) for part in rel_path.parts for pattern in ignore_set):
                continue
            
            try:
                records.append(FileRecord(path=str(rel_path), sha256=hash_file(p)))
            except ValueError:
                 # Should not happen with rglob from root, but safe-guard
                 continue
                 
    except OSError as e:
         raise SnapshotError(f"Error traversing directory {root}: {e}") from e

    # Use UTC timestamp
    timestamp = datetime.now(timezone.utc).timestamp()
    
    return BuildSnapshot(
        root=str(root), 
        created_at=timestamp, 
        files=records
    )


@dataclass
class SnapshotDiff:
    added: Set[str]
    removed: Set[str]
    changed: Set[str]

    def has_changes(self) -> bool:
        return bool(self.added or self.removed or self.changed)


def diff_snapshots(a: BuildSnapshot, b: BuildSnapshot) -> SnapshotDiff:
    """
    Compares two snapshots and returns the differences.

    Returns:
        A SnapshotDiff object containing sets of file paths.
    """
    a_map = {f.path: f.sha256 for f in a.files}
    b_map = {f.path: f.sha256 for f in b.files}

    added = set(b_map.keys()) - set(a_map.keys())
    removed = set(a_map.keys()) - set(b_map.keys())
    changed = {path for path in a_map.keys() & b_map.keys() if a_map[path] != b_map[path]}

    return SnapshotDiff(added=added, removed=removed, changed=changed)


def save_snapshot(snap: BuildSnapshot, path: Path) -> None:
    """Saves a snapshot to a JSON file."""
    try:
        path.write_text(snap.to_json(), encoding="utf-8")
    except OSError as e:
        raise SnapshotError(f"Failed to save snapshot to {path}: {e}") from e


def load_snapshot(path: Path) -> BuildSnapshot:
    """Loads a snapshot from a JSON file."""
    try:
        content = path.read_text(encoding="utf-8")
        return BuildSnapshot.from_json(content)
    except OSError as e:
        raise SnapshotLoadError(f"Failed to read snapshot file {path}: {e}") from e
