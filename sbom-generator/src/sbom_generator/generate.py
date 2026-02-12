"""
SBOM Generation Module.

This module provides functionality to generate SBOMs from file system directories.
It computes SHA256 hashes for files and creates a list of components.
"""
from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Iterable

from .models import Component, SBOM

DEFAULT_IGNORES = {".git", "__pycache__", ".DS_Store"}
logger = logging.getLogger(__name__)


def _hash_file(path: Path) -> str:
    """Compute SHA256 hash of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def generate_directory_sbom(
    root: Path,
    source: str | None = None,
    ignores: Iterable[str] | None = None,
) -> SBOM:
    """
    Generate an SBOM for a directory by hashing all files.

    Args:
        root: The root directory to scan.
        source: Optional source identifier (defaults to root path).
        ignores: Optional list of glob patterns or directory names to ignore.

    Returns:
        A SBOM object containing the file components.
    """
    root = root.resolve()
    comps: list[Component] = []
    
    ignore_set = set(DEFAULT_IGNORES)
    if ignores:
        ignore_set.update(ignores)

    for p in sorted(root.rglob("*")):
        if p.is_dir():
            continue
        if any(part in ignore_set for part in p.parts):
            continue
        if any(p.match(pattern) for pattern in ignore_set):
            continue
        
        try:
            h = _hash_file(p)
        except OSError as e:
            logger.warning(f"Skipping file {p}: {e}")
            continue

        rel = p.relative_to(root)
        comps.append(Component(name=str(rel), version="", path=str(rel), sha256=h))
        
    return SBOM(format="directory-hashes", source=source or str(root), components=comps)
