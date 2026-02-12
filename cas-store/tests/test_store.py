import pytest
from pathlib import Path
import hashlib
from cas_store.store import CAS
from cas_store.exceptions import DigestNotFoundError, InvalidDigestError

def test_put_get_bytes(cas: CAS):
    data = b"hello world"
    digest = cas.put_bytes(data)
    
    assert digest == hashlib.sha256(data).hexdigest()
    assert cas.get_bytes(digest) == data
    assert cas.exists(digest)

def test_put_get_file(cas: CAS, tmp_path: Path):
    data = b"file content" * 1000
    src = tmp_path / "source.txt"
    src.write_bytes(data)
    
    digest = cas.put_file(src)
    assert digest == hashlib.sha256(data).hexdigest()
    
    dest = tmp_path / "dest.txt"
    cas.get_file(digest, dest)
    assert dest.read_bytes() == data

def test_sharding_structure(cas: CAS, cas_root: Path):
    data = b"structure check"
    digest = cas.put_bytes(data)
    
    # Check if file exists in sharded path
    shard_path = cas_root / "objects" / digest[:2] / digest[2:]
    assert shard_path.exists()
    assert shard_path.read_bytes() == data

def test_metadata(cas: CAS):
    data = b"data with meta"
    meta = {"author": "me", "tags": ["test"]}
    digest = cas.put_bytes(data, metadata=meta)
    
    retrieved_meta = cas.metadata(digest)
    assert retrieved_meta == meta

def test_delete(cas: CAS):
    data = b"to be deleted"
    digest = cas.put_bytes(data, metadata={"foo": "bar"})
    
    assert cas.exists(digest)
    cas.delete(digest)
    assert not cas.exists(digest)
    assert cas.metadata(digest) is None

def test_digest_not_found(cas: CAS):
    with pytest.raises(DigestNotFoundError):
        cas.get_bytes("a" * 64)

def test_invalid_digest(cas: CAS):
    with pytest.raises(InvalidDigestError):
        cas.get_bytes("bad-digest")

def test_list(cas: CAS):
    d1 = cas.put_bytes(b"one")
    d2 = cas.put_bytes(b"two")
    
    items = list(cas.list())
    assert len(items) == 2
    assert d1 in items
    assert d2 in items
