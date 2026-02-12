from __future__ import annotations

import contextlib
import fcntl
import json
import logging
from pathlib import Path
from typing import List, Optional

from .exceptions import (
    IndexOutOfRangeError,
    InvalidPayloadError,
    InvalidProofError,
    LogStorageError,
    ProofVerificationError,
)
from .merkle import encode_bytes, hash_leaf, inclusion_proof, merkle_root
from .models import InclusionProof, LogEntry

logger = logging.getLogger(__name__)


class TransparencyLog:
    """
    Filesystem-backed append-only transparency log with Merkle proofs.
    
    Provides cryptographic verifiability through Merkle tree inclusion proofs.
    Once appended, entries cannot be modified without detection.
    
    Thread-safety: Not thread-safe. Use external locking for concurrent access.
    """

    def __init__(self, root_dir: Path):
        """
        Initialize transparency log.
        
        Args:
            root_dir: Directory for log storage
            
        Raises:
            LogStorageError: If initialization fails
        """
        self.root_dir = root_dir
        self.log_path = root_dir / "log.jsonl"
        try:
            self._ensure()
            logger.info(f"Initialized transparency log at {root_dir}")
        except Exception as e:
            logger.error(f"Failed to initialize log: {e}")
            raise LogStorageError(f"Log initialization failed: {e}") from e

    def _ensure(self) -> None:
        """Ensure log directory and file exist."""
        self.root_dir.mkdir(parents=True, exist_ok=True)
        if not self.log_path.exists():
            self.log_path.write_text("")

    @contextlib.contextmanager
    def _lock(self):
        """File-based lock to ensure sequential writes."""
        lock_file = self.root_dir / "log.lock"
        with open(lock_file, "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)


    def entries(self) -> List[LogEntry]:
        """
        Retrieve all log entries.
        
        Returns:
            List of log entries in order
            
        Raises:
            LogStorageError: If reading fails
        """
        if not self.log_path.exists():
            return []
        
        try:
            out: List[LogEntry] = []
            for line in self.log_path.read_text().splitlines():
                if not line.strip():
                    continue
                out.append(LogEntry.model_validate_json(line))
            logger.debug(f"Retrieved {len(out)} log entries")
            return out
        except Exception as e:
            logger.error(f"Failed to read log entries: {e}")
            raise LogStorageError(f"Failed to read log: {e}") from e

    def append(self, payload: dict) -> LogEntry:
        """
        Append new entry to log.
        
        Args:
            payload: JSON-serializable payload
            
        Returns:
            Created log entry
            
        Raises:
            InvalidPayloadError: If payload cannot be serialized
            LogStorageError: If append fails
        """
        try:
            with self._lock():
                entries = self.entries()
                payload_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
                
                leaf = hash_leaf(payload_json.encode())
                entry = LogEntry(
                    index=len(entries),
                    payload=payload_json,
                    leaf_hash=encode_bytes([leaf])[0]
                )
                with self.log_path.open("a") as f:
                    f.write(json.dumps(entry.model_dump(), sort_keys=True) + "\n")
            
            logger.info(f"Appended entry {entry.index} (leaf: {entry.leaf_hash[:16]}...)")
            return entry
        except (TypeError, ValueError) as e:
            logger.error(f"Invalid payload: {e}")
            raise InvalidPayloadError(f"Payload serialization failed: {e}") from e
        except Exception as e:
            logger.error(f"Failed to append entry: {e}")
            raise LogStorageError(f"Append failed: {e}") from e

    def root(self) -> Optional[str]:
        """
        Calculate current Merkle root.
        
        Returns:
            Base64-encoded Merkle root, or None if log is empty
            
        Raises:
            LogStorageError: If calculation fails
        """
        try:
            entries = self.entries()
            if not entries:
                return None
            leaves = [hash_leaf(e.payload.encode()) for e in entries]
            root_bytes = merkle_root(leaves)
            return encode_bytes([root_bytes])[0] if root_bytes else None
        except Exception as e:
            logger.error(f"Failed to calculate root: {e}")
            raise LogStorageError(f"Root calculation failed: {e}") from e

    def get_proof(self, index: int) -> InclusionProof:
        """
        Generate inclusion proof for entry at index.
        
        Args:
            index: Entry index (0-based)
            
        Returns:
            Inclusion proof
            
        Raises:
            IndexOutOfRangeError: If index is invalid
            LogStorageError: If proof generation fails
        """
        try:
            entries = self.entries()
            if index < 0 or index >= len(entries):
                raise IndexOutOfRangeError(f"Index {index} out of range [0, {len(entries)})")
            
            leaves = [hash_leaf(e.payload.encode()) for e in entries]
            root_bytes, proof = inclusion_proof(leaves, index)
            
            proof_obj = InclusionProof(
                leaf_index=index,
                root_hash=encode_bytes([root_bytes])[0],
                hashes=encode_bytes(proof),
            )
            logger.debug(f"Generated proof for index {index}")
            return proof_obj
        except IndexOutOfRangeError:
            raise
        except Exception as e:
            logger.error(f"Failed to generate proof: {e}")
            raise LogStorageError(f"Proof generation failed: {e}") from e

    def verify(self, proof: InclusionProof) -> bool:
        """
        Verify inclusion proof.
        
        Args:
            proof: Inclusion proof to verify
            
        Returns:
            True if proof is valid
            
        Raises:
            InvalidProofError: If proof is malformed
            ProofVerificationError: If verification fails
        """
        try:
            entries = self.entries()
            if proof.leaf_index >= len(entries):
                raise InvalidProofError(f"Proof index {proof.leaf_index} exceeds log size {len(entries)}")
            
            leaf = hash_leaf(entries[proof.leaf_index].payload.encode())
            
            import base64
            expected_root = base64.b64decode(proof.root_hash.encode())
            neighbors = [base64.b64decode(h.encode()) for h in proof.hashes]
            
            from .merkle import verify_inclusion
            result = verify_inclusion(leaf, proof.leaf_index, len(entries), neighbors, expected_root)
            
            if result:
                logger.info(f"Proof verified for index {proof.leaf_index}")
            else:
                logger.warning(f"Proof verification failed for index {proof.leaf_index}")
            
            return result
        except InvalidProofError:
            raise
        except Exception as e:
            logger.error(f"Verification error: {e}")
            raise ProofVerificationError(f"Verification failed: {e}") from e
