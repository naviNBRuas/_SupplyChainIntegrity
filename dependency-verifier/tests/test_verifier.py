import hashlib
import base64
import pytest
from dependency_verifier.models import SBOM, DependencyEntry
from dependency_verifier.verifier import verify_sbom, verify_entry, hash_file

def create_artifact(path, content=b"content"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    h = hashlib.sha256(content).hexdigest()
    return h

def test_hash_file(tmp_path):
    f = tmp_path / "test.file"
    content = b"hello world"
    f.write_bytes(content)
    digest = hash_file(f)
    assert digest == hashlib.sha256(content).hexdigest()

def test_verify_entry_missing_file(tmp_path):
    entry = DependencyEntry(name="a", version="1", path="missing", sha256="a"*64)
    res = verify_entry(tmp_path, entry)
    assert not res.ok
    assert "missing file" in res.reason

def test_verify_entry_sha_mismatch(tmp_path):
    f = tmp_path / "foo"
    real_sha = create_artifact(f, b"content")
    
    # Intentionally wrong SHA
    wrong_sha = "b" * 64
    entry = DependencyEntry(name="a", version="1", path="foo", sha256=wrong_sha)
    res = verify_entry(tmp_path, entry)
    assert not res.ok
    assert "sha256 mismatch" in res.reason

def test_verify_entry_success(tmp_path):
    f = tmp_path / "foo"
    real_sha = create_artifact(f, b"content")
    
    entry = DependencyEntry(name="a", version="1", path="foo", sha256=real_sha)
    res = verify_entry(tmp_path, entry)
    assert res.ok

def test_verify_entry_signature_valid(tmp_path, signer, public_key_pem):
    f = tmp_path / "foo"
    real_sha = create_artifact(f, b"content")
    
    sig = base64.b64encode(signer(real_sha.encode())).decode()
    
    entry = DependencyEntry(
        name="a", version="1", path="foo", sha256=real_sha,
        signature=sig, public_key=public_key_pem
    )
    res = verify_entry(tmp_path, entry)
    assert res.ok

def test_verify_entry_signature_invalid(tmp_path, public_key_pem):
    f = tmp_path / "foo"
    real_sha = create_artifact(f, b"content")
    
    # Wrong signature
    sig = base64.b64encode(b"wrong").decode()
    
    entry = DependencyEntry(
        name="a", version="1", path="foo", sha256=real_sha,
        signature=sig, public_key=public_key_pem
    )
    res = verify_entry(tmp_path, entry)
    assert not res.ok
    assert "signature invalid" in res.reason

def test_verify_sbom(tmp_path):
    f1 = tmp_path / "1"
    sha1 = create_artifact(f1, b"1")
    
    f2 = tmp_path / "2"
    # Don't create f2 to trigger failure
    
    sbom = SBOM(dependencies=[
        DependencyEntry(name="1", version="1", path="1", sha256=sha1),
        DependencyEntry(name="2", version="1", path="2", sha256="a"*64)
    ])
    
    results = verify_sbom(sbom, tmp_path)
    assert len(results) == 2
    assert results[0].ok
    assert not results[1].ok

def test_path_traversal_detection(tmp_path):
    # Create a base dir
    base = tmp_path / "base"
    base.mkdir()
    
    # Create a file outside
    outside = tmp_path / "outside"
    outside.touch()
    
    # Try to reference it via traversal
    entry = DependencyEntry(
        name="bad",
        version="1.0",
        path="../outside",
        sha256="a"*64
    )
    
    # verify_entry should return fail result due to traversal detection
    result = verify_entry(base, entry)
    assert not result.ok
    assert "Path traversal detected" in result.reason