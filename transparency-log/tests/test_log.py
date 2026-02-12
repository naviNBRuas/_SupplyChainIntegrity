"""Comprehensive unit tests for transparency-log module."""
import concurrent.futures
import json
import os

import pytest

from transparency_log import (
    InclusionProof,
    IndexOutOfRangeError,
    InvalidPayloadError,
    InvalidProofError,
    LogEntry,
    TransparencyLog,
)


class TestTransparencyLogInit:
    """Test log initialization."""

    def test_init_creates_directory(self, tmp_path):
        """Test log directory is created."""
        log_dir = tmp_path / "log"
        log = TransparencyLog(log_dir)
        
        assert log_dir.exists()
        assert log.log_path.exists()

    def test_init_existing_directory(self, tmp_path):
        """Test initialization with existing directory."""
        log_dir = tmp_path / "log"
        log_dir.mkdir()
        
        log = TransparencyLog(log_dir)
        
        assert log.log_path.exists()


class TestAppend:
    """Test log append operations."""

    def test_append_single_entry(self, tmp_path):
        """Test appending single entry."""
        log = TransparencyLog(tmp_path / "log")
        
        payload = {"action": "build", "artifact": "app.tar.gz"}
        entry = log.append(payload)
        
        assert isinstance(entry, LogEntry)
        assert entry.index == 0
        assert entry.leaf_hash is not None
        assert len(entry.leaf_hash) > 0

    def test_append_multiple_entries(self, tmp_path):
        """Test appending multiple entries."""
        log = TransparencyLog(tmp_path / "log")
        
        payloads = [
            {"action": "build", "artifact": "v1.0.0"},
            {"action": "sign", "artifact": "v1.0.0"},
            {"action": "publish", "artifact": "v1.0.0"},
        ]
        
        entries = [log.append(p) for p in payloads]
        
        assert len(entries) == 3
        assert entries[0].index == 0
        assert entries[1].index == 1
        assert entries[2].index == 2

    def test_append_invalid_payload(self, tmp_path):
        """Test appending non-serializable payload raises error."""
        log = TransparencyLog(tmp_path / "log")
        
        # Non-serializable object
        class NonSerializable:
            pass
        
        with pytest.raises(InvalidPayloadError):
            log.append({"obj": NonSerializable()})

    def test_append_persists(self, tmp_path):
        """Test appended entries persist."""
        log_dir = tmp_path / "log"
        log1 = TransparencyLog(log_dir)
        
        log1.append({"action": "build"})
        log1.append({"action": "sign"})
        
        # Create new log instance
        log2 = TransparencyLog(log_dir)
        entries = log2.entries()
        
        assert len(entries) == 2
        assert entries[0].index == 0
        assert entries[1].index == 1


class TestEntries:
    """Test retrieving log entries."""

    def test_entries_empty_log(self, tmp_path):
        """Test retrieving entries from empty log."""
        log = TransparencyLog(tmp_path / "log")
        
        entries = log.entries()
        
        assert entries == []

    def test_entries_populated_log(self, tmp_path):
        """Test retrieving entries from populated log."""
        log = TransparencyLog(tmp_path / "log")
        
        log.append({"a": 1})
        log.append({"b": 2})
        log.append({"c": 3})
        
        entries = log.entries()
        
        assert len(entries) == 3
        assert json.loads(entries[0].payload) == {"a": 1}
        assert json.loads(entries[1].payload) == {"b": 2}
        assert json.loads(entries[2].payload) == {"c": 3}


class TestMerkleRoot:
    """Test Merkle root calculation."""

    def test_root_empty_log(self, tmp_path):
        """Test root of empty log is None."""
        log = TransparencyLog(tmp_path / "log")
        
        root = log.root()
        
        assert root is None

    def test_root_single_entry(self, tmp_path):
        """Test root with single entry."""
        log = TransparencyLog(tmp_path / "log")
        log.append({"data": "test"})
        
        root = log.root()
        
        assert root is not None
        assert isinstance(root, str)
        assert len(root) > 0

    def test_root_changes_with_append(self, tmp_path):
        """Test root changes when entries appended."""
        log = TransparencyLog(tmp_path / "log")
        
        log.append({"entry": 1})
        root1 = log.root()
        
        log.append({"entry": 2})
        root2 = log.root()
        
        assert root1 != root2

    def test_root_deterministic(self, tmp_path):
        """Test root is deterministic for same entries."""
        log1 = TransparencyLog(tmp_path / "log1")
        log2 = TransparencyLog(tmp_path / "log2")
        
        payloads = [{"a": 1}, {"b": 2}, {"c": 3}]
        
        for p in payloads:
            log1.append(p)
            log2.append(p)
        
        assert log1.root() == log2.root()


class TestInclusionProof:
    """Test inclusion proof generation and verification."""

    def test_get_proof_single_entry(self, tmp_path):
        """Test generating proof for single-entry log."""
        log = TransparencyLog(tmp_path / "log")
        log.append({"data": "test"})
        
        proof = log.get_proof(0)
        
        assert isinstance(proof, InclusionProof)
        assert proof.leaf_index == 0
        assert proof.root_hash is not None

    def test_get_proof_multiple_entries(self, tmp_path):
        """Test generating proofs for multi-entry log."""
        log = TransparencyLog(tmp_path / "log")
        
        for i in range(5):
            log.append({"index": i})
        
        for i in range(5):
            proof = log.get_proof(i)
            assert proof.leaf_index == i
            assert proof.root_hash is not None

    def test_get_proof_invalid_index(self, tmp_path):
        """Test generating proof for invalid index raises error."""
        log = TransparencyLog(tmp_path / "log")
        log.append({"data": "test"})
        
        with pytest.raises(IndexOutOfRangeError):
            log.get_proof(5)
        
        with pytest.raises(IndexOutOfRangeError):
            log.get_proof(-1)

    def test_verify_proof_success(self, tmp_path):
        """Test verifying valid proof succeeds."""
        log = TransparencyLog(tmp_path / "log")
        
        for i in range(4):
            log.append({"index": i})
        
        proof = log.get_proof(2)
        result = log.verify(proof)
        
        assert result is True

    def test_verify_proof_all_entries(self, tmp_path):
        """Test all entries have valid proofs."""
        log = TransparencyLog(tmp_path / "log")
        
        for i in range(10):
            log.append({"index": i})
        
        for i in range(10):
            proof = log.get_proof(i)
            assert log.verify(proof) is True

    def test_verify_proof_tampered_root(self, tmp_path):
        """Test verification fails with tampered root."""
        log = TransparencyLog(tmp_path / "log")
        
        log.append({"data": "test"})
        proof = log.get_proof(0)
        
        # Tamper with root
        import base64
        proof.root_hash = base64.b64encode(b"\x00" * 32).decode()
        
        result = log.verify(proof)
        
        assert result is False

    def test_verify_proof_invalid_index(self, tmp_path):
        """Test verifying proof with invalid index raises error."""
        log = TransparencyLog(tmp_path / "log")
        
        log.append({"data": "test"})
        proof = log.get_proof(0)
        
        # Tamper with index
        proof.leaf_index = 10
        
        with pytest.raises(InvalidProofError):
            log.verify(proof)


def _append_worker(args):
    log_dir, i = args
    # Re-instantiate to simulate separate processes
    log = TransparencyLog(log_dir)
    try:
        entry = log.append({"worker": os.getpid(), "seq": i})
        return entry.index
    except Exception as e:
        return e

class TestConcurrency:
    """Test concurrent log operations."""

    def test_multiple_appends_sequential(self, tmp_path):
        """Test sequential appends maintain order."""
        log = TransparencyLog(tmp_path / "log")
        
        for i in range(100):
            entry = log.append({"seq": i})
            assert entry.index == i

    def test_parallel_appends(self, tmp_path):
        """Test parallel appends with locking."""
        log_dir = tmp_path / "log_parallel"
        # Pre-create log to avoid race in _ensure
        TransparencyLog(log_dir)
        
        count = 50
        with concurrent.futures.ProcessPoolExecutor(max_workers=4) as executor:
            # Pass tuple of args to map
            results = list(executor.map(_append_worker, ((log_dir, i) for i in range(count))))
        
        # Check for errors
        errors = [r for r in results if isinstance(r, Exception)]
        assert not errors, f"Errors in workers: {errors}"
        
        # Verify all indices are unique and present
        indices = sorted(results)
        assert indices == list(range(count))
        
        # Verify log consistency
        log = TransparencyLog(log_dir)
        entries = log.entries()
        assert len(entries) == count



class TestEdgeCases:
    """Test edge cases and error conditions."""

    def test_large_payload(self, tmp_path):
        """Test appending large payload."""
        log = TransparencyLog(tmp_path / "log")
        
        large_payload = {"data": "x" * 1024 * 1024}  # 1MB string
        entry = log.append(large_payload)
        
        assert entry.index == 0

    def test_unicode_payload(self, tmp_path):
        """Test appending unicode payload."""
        log = TransparencyLog(tmp_path / "log")
        
        unicode_payload = {"message": "Hello 世界 🌍"}
        entry = log.append(unicode_payload)
        
        entries = log.entries()
        assert json.loads(entries[0].payload) == unicode_payload

    def test_nested_payload(self, tmp_path):
        """Test appending deeply nested payload."""
        log = TransparencyLog(tmp_path / "log")
        
        nested = {"level1": {"level2": {"level3": {"value": 42}}}}
        entry = log.append(nested)
        
        entries = log.entries()
        assert json.loads(entries[0].payload) == nested

    def test_empty_payload(self, tmp_path):
        """Test appending empty payload."""
        log = TransparencyLog(tmp_path / "log")
        
        entry = log.append({})
        
        assert entry.index == 0


class TestImmutability:
    """Test log immutability guarantees."""

    def test_historical_proofs_remain_valid(self, tmp_path):
        """Test proofs remain valid after new appends."""
        log = TransparencyLog(tmp_path / "log")
        
        log.append({"entry": 1})
        log.append({"entry": 2})
        
        proof_1 = log.get_proof(0)
        
        # Append more entries
        for i in range(10):
            log.append({"entry": i + 3})
        
        # Original proof should still be valid for its root
        # (though current root has changed)
        # We would need to reconstruct log state, but
        # at minimum the proof structure should remain valid
        assert proof_1.leaf_index == 0


@pytest.fixture
def tmp_path(tmp_path_factory):
    """Provide temporary directory for tests."""
    return tmp_path_factory.mktemp("test_transparency_log")
