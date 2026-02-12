from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict

from transparency_log.log import TransparencyLog


logger = logging.getLogger(__name__)


class BinaryTransparencyError(Exception):
    """Base exception for binary transparency errors."""
    pass


class BinaryLedger:
    """Interface for the binary transparency ledger."""

    def __init__(self, root: Path) -> None:
        """Initialize the ledger wrapper.
        
        Args:
            root: Root directory for the transparency log storage.
        """
        self.root_path = root
        self.log = TransparencyLog(root)
        logger.debug(f"Initialized BinaryLedger at {root}")

    def publish(self, artifact_digest: str, metadata: Dict[str, Any] | None = None) -> Any:
        """Publish an artifact entry to the ledger.

        Args:
            artifact_digest: The hash of the artifact (e.g. 'sha256:...')
            metadata: Optional dictionary of metadata.

        Returns:
            The created log entry.

        Raises:
            ValueError: If artifact_digest is invalid.
            BinaryTransparencyError: If publishing fails.
        """
        if not artifact_digest or not isinstance(artifact_digest, str):
            raise ValueError("Artifact digest must be a non-empty string.")
        
        if ":" not in artifact_digest:
            raise ValueError(f"Artifact digest '{artifact_digest}' must be in 'algo:hash' format.")

        logger.info(f"Publishing artifact {artifact_digest} with metadata keys: {list(metadata.keys()) if metadata else []}")

        try:
            payload = {"digest": artifact_digest, "metadata": metadata or {}}
            entry = self.log.append(payload)
            logger.debug(f"Published entry index={getattr(entry, 'index', 'unknown')}")
            return entry
        except Exception as e:
            logger.error(f"Failed to publish artifact {artifact_digest}: {e}")
            raise BinaryTransparencyError(f"Failed to publish artifact: {e}") from e

    def root(self) -> str:
        """Get the current Merkle root of the log."""
        try:
            r = self.log.root()
            logger.debug(f"Current root: {r}")
            return r
        except Exception as e:
            raise BinaryTransparencyError(f"Failed to get root: {e}") from e

    def proof(self, index: int) -> Any:
        """Get an inclusion proof for a specific index."""
        try:
            logger.debug(f"Fetching proof for index {index}")
            return self.log.get_proof(index)
        except Exception as e:
            raise BinaryTransparencyError(f"Failed to get proof for index {index}: {e}") from e

    def verify(self, proof: Any) -> bool:
        """Verify an inclusion proof against the local log state."""
        try:
            valid = self.log.verify(proof)
            logger.debug(f"Verification result for proof: {valid}")
            return valid
        except Exception as e:
            logger.error(f"Verification error: {e}")
            return False
