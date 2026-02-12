import pytest
from pydantic import ValidationError
from dependency_verifier.models import SBOM, DependencyEntry

def test_dependency_entry_valid():
    entry = DependencyEntry(
        name="libfoo",
        version="1.0.0",
        path="libs/libfoo.tgz",
        sha256="a" * 64
    )
    assert entry.name == "libfoo"
    assert entry.sha256 == "a" * 64

def test_dependency_entry_sha256_validation():
    with pytest.raises(ValidationError):
        DependencyEntry(
            name="libfoo",
            version="1.0.0",
            path="libs/libfoo.tgz",
            sha256="short"
        )

def test_dependency_entry_lowercase_sha256():
    sha = "A" * 64
    entry = DependencyEntry(
        name="libfoo",
        version="1.0.0",
        path="libs/libfoo.tgz",
        sha256=sha
    )
    assert entry.sha256 == sha.lower()

def test_sbom_parsing():
    json_data = """
    {
        "source": "ci/1",
        "dependencies": [
            {
                "name": "dep1",
                "version": "1.0",
                "path": "dep1.tgz",
                "sha256": "0000000000000000000000000000000000000000000000000000000000000001"
            }
        ]
    }
    """
    sbom = SBOM.model_validate_json(json_data)
    assert len(sbom.dependencies) == 1
    assert sbom.dependencies[0].name == "dep1"

def test_sbom_resolve_path_absolute(tmp_path):
    entry = DependencyEntry(
        name="d", version="1", path="/abs/path/file", sha256="a"*64
    )
    resolved = entry.resolve_path(tmp_path)
    assert str(resolved) == "/abs/path/file"

def test_sbom_resolve_path_relative(tmp_path):
    entry = DependencyEntry(
        name="d", version="1", path="rel/path/file", sha256="a"*64
    )
    resolved = entry.resolve_path(tmp_path)
    assert resolved == tmp_path / "rel/path/file"

def test_sbom_resolve_path_traversal(tmp_path):
    base = tmp_path / "base"
    base.mkdir()
    
    entry = DependencyEntry(
        name="d", version="1", path="../outside", sha256="a"*64
    )
    
    with pytest.raises(ValueError, match="Path traversal detected"):
        entry.resolve_path(base)