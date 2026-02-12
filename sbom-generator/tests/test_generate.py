import tempfile
from pathlib import Path
from sbom_generator.generate import generate_directory_sbom

def test_generate_directory_sbom():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "file1.txt").write_text("content1")
        (root / "subdir").mkdir()
        (root / "subdir" / "file2.txt").write_text("content2")
        
        sbom = generate_directory_sbom(root, source="test-source")
        
        assert len(sbom.components) == 2
        assert sbom.source == "test-source"
        paths = sorted([c.path for c in sbom.components])
        # relative paths based on implementation
        assert "file1.txt" in paths
        
def test_generate_directory_sbom_with_ignores():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "keep.txt").write_text("keep")
        (root / "ignore.log").write_text("ignore")
        (root / "vendor").mkdir()
        (root / "vendor" / "lib.js").write_text("lib")
        
        sbom = generate_directory_sbom(root, ignores=["*.log", "vendor"])
        
        paths = [c.path for c in sbom.components]
        assert "keep.txt" in paths
        assert "ignore.log" not in paths
        assert "vendor" not in paths # Directory ignored
        # Since 'vendor' is in ignores, files inside it should be skipped if the logic checks parts
        # The current implementation checks: `if any(part in ignore_set for part in p.parts):`
        # So "vendor" in path parts should ignore it.
        assert not any("vendor" in p for p in paths)
