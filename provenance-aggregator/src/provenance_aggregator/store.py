from __future__ import annotations

import logging
import urllib.parse
from pathlib import Path
from typing import List, Optional

from .models import EvidenceBundle

logger = logging.getLogger(__name__)


class EvidenceStore:
    """Filesystem store for evidence bundles."""

    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, artifact_id: str) -> Path:
        # URL encode to ensure filesystem safety while preserving reversibility
        safe = urllib.parse.quote(artifact_id, safe='')
        return self.root / f"{safe}.json"

    def put(self, bundle: EvidenceBundle) -> None:
        p = self._path(bundle.artifact_id)
        logger.info(f"Storing evidence for {bundle.artifact_id} at {p}")
        p.write_text(bundle.to_json())

    def get(self, artifact_id: str) -> Optional[EvidenceBundle]:
        p = self._path(artifact_id)
        if not p.exists():
            logger.debug(f"Evidence for {artifact_id} not found at {p}")
            return None
        try:
            return EvidenceBundle.from_json(p.read_text())
        except Exception as e:
            logger.error(f"Failed to parse evidence for {artifact_id} from {p}: {e}")
            raise

    def list(self) -> List[str]:
        # Decode filenames back to artifact_ids
        return sorted([urllib.parse.unquote(p.stem) for p in self.root.glob("*.json")])

    def delete(self, artifact_id: str) -> None:
        p = self._path(artifact_id)
        if p.exists():
            logger.info(f"Deleting evidence for {artifact_id}")
            p.unlink()
        else:
            logger.warning(f"Attempted to delete non-existent evidence for {artifact_id}")