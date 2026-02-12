import json
from pathlib import Path
from tamper_detection.manifest import create_manifest, diff_manifest, save_manifest, load_manifest

def test_workflow(tmp_path: Path):
    # Setup files
    root = tmp_path / "data"
    root.mkdir()
    (root / "file1.txt").write_text("content1")
    (root / "file2.txt").write_text("content2")
    (root / ".git").mkdir()
    (root / ".git" / "HEAD").write_text("ref: refs/heads/main")

    # Record
    manifest = create_manifest(root)
    # Check ignores
    assert len(manifest.files) == 2
    assert any(f.path == "file1.txt" for f in manifest.files)
    assert not any(f.path.startswith(".git") for f in manifest.files)

    # Save and Load
    out_path = tmp_path / "manifest.json"
    save_manifest(manifest, out_path)
    loaded = load_manifest(out_path)
    assert loaded.root == str(root.resolve())
    assert len(loaded.files) == 2

    # Check clean state
    diff = diff_manifest(loaded, root)
    assert not diff["added"]
    assert not diff["removed"]
    assert not diff["changed"]

    # Modify
    (root / "file1.txt").write_text("content1-changed")
    (root / "file3.txt").write_text("content3")
    (root / "file2.txt").unlink()

    # Check diff
    diff = diff_manifest(loaded, root)
    assert "file1.txt" in diff["changed"]
    assert "file3.txt" in diff["added"]
    assert "file2.txt" in diff["removed"]
