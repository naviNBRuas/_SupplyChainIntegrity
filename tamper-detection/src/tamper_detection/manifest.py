from __future__ import annotations

import hashlib
import json
import logging
import fnmatch
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Set, Optional, Iterable

IGNORES = {".git", ".DS_Store", "__pycache__"}

logger = logging.getLogger(__name__)


@dataclass
class FileEntry:
    """Represents a single file's integrity data."""
    path: str
    sha256: str


@dataclass
class IntegrityManifest:
    """The complete integrity manifest containing metadata and file hashes."""
    root: str
    created_at: int
    files: List[FileEntry]

    def to_json(self) -> str:
        """Serialize the manifest to a JSON string."""
        payload = {
            "root": self.root,
            "created_at": self.created_at,
            "files": [f.__dict__ for f in self.files],
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))

    @staticmethod
    def from_json(raw: str) -> "IntegrityManifest":
        """Deserialize a manifest from a JSON string."""
        try:
            obj = json.loads(raw)
            files = [FileEntry(**f) for f in obj.get("files", [])]
            return IntegrityManifest(root=obj["root"], created_at=obj["created_at"], files=files)
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            raise ValueError(f"Invalid manifest format: {e}") from e


def hash_file(path: Path) -> str:
    """
    Compute the SHA256 hash of a file.
    
    Args:
        path: Path to the file.
        
    Returns:
        Hex digest of the SHA256 hash.
        
    Raises:
        OSError: If the file cannot be opened or read.
    """
    h = hashlib.sha256()
    try:
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError as e:
        logger.error(f"Failed to hash {path}: {e}")
        raise


def _is_ignored(path: Path, root: Path, ignores: Set[str]) -> bool:
    """
    Check if a path should be ignored based on ignore patterns.
    
    Args:
        path: The file path to check.
        root: The root directory of the scan.
        ignores: Set of ignore patterns (glob-style or directory names).
        
    Returns:
        True if the path should be ignored, False otherwise.
    """
    rel_path = str(path.relative_to(root))
    # check parts for directory ignores
    for part in path.parts:
         if part in ignores:
             return True
    
    # check glob patterns
    for pattern in ignores:
        if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(path.name, pattern):
            return True
            
    return False


def create_manifest(root: Path, ignore_patterns: Optional[Iterable[str]] = None) -> IntegrityManifest:
    """
    Create an integrity manifest for a directory.
    
    Args:
        root: The root directory to scan.
        ignore_patterns: Optional list of glob patterns to ignore.
        
    Returns:
        An IntegrityManifest object.
        
    Raises:
        OSError: If the root directory cannot be traversed.
    """
    root = root.resolve()
    effective_ignores = set(IGNORES)
    if ignore_patterns:
        effective_ignores.update(ignore_patterns)

    entries: List[FileEntry] = []
    try:
        for p in sorted(root.rglob("*")):
            if p.is_dir():
                continue
            if _is_ignored(p, root, effective_ignores):
                continue
            
            try:
                rel = p.relative_to(root)
                entries.append(FileEntry(path=str(rel), sha256=hash_file(p)))
            except OSError as e:
                logger.warning(f"Skipping inaccessible file {p}: {e}")
                
    except OSError as e:
        logger.error(f"Error traversing directory {root}: {e}")
        raise

    return IntegrityManifest(root=str(root), created_at=int(datetime.now(timezone.utc).timestamp()), files=entries)


def diff_manifest(manifest: IntegrityManifest, root: Path, ignore_patterns: Optional[Iterable[str]] = None) -> Dict[str, Set[str]]:
    """
    Compare a recorded manifest against the current state of the directory.
    
    Args:
        manifest: The loaded IntegrityManifest.
        root: The root directory to check.
        ignore_patterns: Optional list of glob patterns to ignore (merged with defaults).
        
    Returns:
        A dictionary with keys 'added', 'removed', 'changed', 'unreadable', containing sets of file paths.
    """
    root = root.resolve()
    effective_ignores = set(IGNORES)
    if ignore_patterns:
        effective_ignores.update(ignore_patterns)

    current_hashes: Dict[str, str] = {}
    unreadable: Set[str] = set()

    try:
        for p in sorted(root.rglob("*")):
            if p.is_dir():
                continue
            if _is_ignored(p, root, effective_ignores):
                continue
            
            rel = str(p.relative_to(root))
            try:
                current_hashes[rel] = hash_file(p)
            except OSError:
                unreadable.add(rel)

    except OSError as e:
         logger.error(f"Error traversing directory {root}: {e}")
         raise

    manifest_map = {f.path: f.sha256 for f in manifest.files}

    # Added: present in current but not in manifest
    added = set(current_hashes.keys()) - set(manifest_map.keys())
    
    # Removed: present in manifest but not in current (and not unreadable)
    removed = set(manifest_map.keys()) - set(current_hashes.keys()) - unreadable
    
    changed = {path for path in manifest_map.keys() & current_hashes.keys() if manifest_map[path] != current_hashes[path]}

    return {"added": added, "removed": removed, "changed": changed, "unreadable": unreadable}


def save_manifest(manifest: IntegrityManifest, path: Path) -> None:
    """Save the manifest to a file."""
    path.write_text(manifest.to_json())


def load_manifest(path: Path) -> IntegrityManifest:
    """Load the manifest from a file."""
    return IntegrityManifest.from_json(path.read_text())
