import pytest
from pathlib import Path
from provenance_aggregator.store import EvidenceStore
from provenance_aggregator.models import EvidenceBundle

@pytest.fixture
def store(tmp_path):
    return EvidenceStore(tmp_path / "store")

def test_put_get(store):
    bundle = EvidenceBundle(artifact_id="pkg:test/1", artifact_digest="sha256:abc")
    store.put(bundle)
    
    retrieved = store.get("pkg:test/1")
    assert retrieved is not None
    assert retrieved.artifact_id == "pkg:test/1"
    assert retrieved.artifact_digest == "sha256:abc"

def test_get_missing(store):
    assert store.get("missing") is None

def test_list(store):
    b1 = EvidenceBundle(artifact_id="a")
    b2 = EvidenceBundle(artifact_id="b")
    store.put(b1)
    store.put(b2)
    
    items = store.list()
    # Note: Current implementation returns filenames or similar, let's check basic logic
    # The current store.list() returns file stems. "a" -> "a", "b" -> "b"
    assert "a" in items
    assert "b" in items

def test_delete(store):
    b = EvidenceBundle(artifact_id="del")
    store.put(b)
    assert store.get("del") is not None
    store.delete("del")
    assert store.get("del") is None
