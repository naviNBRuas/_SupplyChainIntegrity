from __future__ import annotations

import logging
import os
from fnmatch import fnmatch
from pathlib import Path
from typing import Iterable, List, Set, Type

from .detectors import BaseDetector, ConfigDetector, Finding, SecretDetector

logger = logging.getLogger(__name__)

DEFAULT_IGNORES = {
    ".git", "__pycache__", ".DS_Store", "*.pyc", "*.so", "*.dll", "*.dylib", 
    ".venv", "venv", "node_modules", ".idea", ".vscode", "dist", "build"
}

# Heuristic to detect binary files (checking for null bytes)
def is_binary(content: bytes) -> bool:
    return b"\0" in content[:1024]

class Scanner:
    def __init__(self, detectors: List[BaseDetector] | None = None, ignores: Iterable[str] | None = None):
        self.detectors = detectors or [SecretDetector(), ConfigDetector()]
        self.ignores = set(ignores or []) | DEFAULT_IGNORES

    def should_ignore(self, path: Path) -> bool:
        # Check against patterns
        # We check both the full name and parts
        path_str = str(path)
        name = path.name
        
        for pattern in self.ignores:
            if fnmatch(name, pattern) or fnmatch(path_str, pattern):
                return True
            # Also check if any parent directory matches a directory pattern
            # (simple approach: if pattern is a plain name like 'venv', check parts)
            if pattern in path.parts:
                return True
        return False

    def scan(self, root: Path) -> List[Finding]:
        findings: List[Finding] = []
        
        if not root.exists():
            logger.error(f"Root path does not exist: {root}")
            return findings

        # Use os.walk to allow pruning directories
        
        for dirpath, dirnames, filenames in os.walk(root):
            # Convert to Path for consistency with existing logic
            current_dir = Path(dirpath)
            
            # Modify dirnames in-place to skip ignored directories
            # We must iterate a copy to modify the list safely
            # Note: dirnames contains just the names, not full paths
            for d in list(dirnames):
                full_dir_path = current_dir / d
                if self.should_ignore(full_dir_path):
                    dirnames.remove(d)
            
            # If the current directory itself is ignored (shouldn't happen if pruning works, 
            # but for root or if logic changes), skip files
            if self.should_ignore(current_dir) and current_dir != root:
                continue

            for f in filenames:
                file_path = current_dir / f
                if self.should_ignore(file_path):
                    continue
                
                try:
                    # Read as bytes first to check binary
                    raw_content = file_path.read_bytes()
                    if is_binary(raw_content):
                        continue
                        
                    content = raw_content.decode("utf-8", errors="replace")
                except Exception as e:
                    logger.warning(f"Could not read {file_path}: {e}")
                    continue

                relative_path = file_path.relative_to(root)
                
                for detector in self.detectors:
                    try:
                        det_findings = detector.check(relative_path, content)
                        findings.extend(det_findings)
                    except Exception as e:
                        logger.error(f"Detector {detector.__class__.__name__} failed on {file_path}: {e}")
                        
        return findings

# Backward compatibility wrapper
def scan_path(root: Path, allowlist: Iterable[str] | None = None) -> List[Finding]:
    scanner = Scanner(ignores=allowlist)
    return scanner.scan(root)