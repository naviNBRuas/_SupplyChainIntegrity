import json
import pytest
from pathlib import Path
from click.testing import CliRunner
from tamper_detection.manifest import create_manifest, diff_manifest, IntegrityManifest, load_manifest
from tamper_detection.cli import cli

def test_custom_ignores(tmp_path: Path):
    root = tmp_path / "data"
    root.mkdir()
    (root / "include.txt").write_text("keep")
    (root / "exclude.log").write_text("drop")
    (root / "nested").mkdir()
    (root / "nested" / "temp.tmp").write_text("drop")
    (root / "nested" / "keep.me").write_text("keep")

    manifest = create_manifest(root, ignore_patterns=["*.log", "*.tmp"])
    
    paths = {f.path for f in manifest.files}
    assert "include.txt" in paths
    assert str(Path("nested/keep.me")) in paths
    assert "exclude.log" not in paths
    assert str(Path("nested/temp.tmp")) not in paths

def test_corrupt_manifest(tmp_path: Path):
    bad_manifest = tmp_path / "bad.json"
    bad_manifest.write_text("{ broken json")
    
    with pytest.raises(ValueError, match="Invalid manifest format"):
        load_manifest(bad_manifest)

def test_cli_ignores(tmp_path: Path):
    runner = CliRunner()
    root = tmp_path / "repo"
    root.mkdir()
    (root / "a.py").write_text("code")
    (root / "b.pyc").write_text("binary")
    
    manifest_path = tmp_path / "manifest.json"
    
    # Record with ignore
    result = runner.invoke(cli, ["record", str(root), "--out", str(manifest_path), "--ignore", "*.pyc"])
    assert result.exit_code == 0
    assert "Recorded manifest" in result.output
    
    # Check content
    manifest = load_manifest(manifest_path)
    paths = {f.path for f in manifest.files}
    assert "a.py" in paths
    assert "b.pyc" not in paths

def test_cli_tamper_detection(tmp_path: Path):
    runner = CliRunner()
    root = tmp_path / "repo"
    root.mkdir()
    (root / "file.txt").write_text("v1")
    manifest_path = tmp_path / "manifest.json"
    
    # Record
    runner.invoke(cli, ["record", str(root), "--out", str(manifest_path)])
    
    # Tamper
    (root / "file.txt").write_text("v2")
    
    # Check
    result = runner.invoke(cli, ["check", str(root), str(manifest_path)])
    assert result.exit_code != 0
    assert "Tampering detected" in result.output
    assert "Changed (1)" in result.output

def test_cli_nonexistent_root():
    runner = CliRunner()
    result = runner.invoke(cli, ["record", "/non/existent/path", "--out", "m.json"])
    assert result.exit_code != 0
