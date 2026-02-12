import pytest
import os
from pathlib import Path
from tamper_detection.manifest import create_manifest, diff_manifest, save_manifest, load_manifest

@pytest.mark.skipif(os.name == "nt", reason="chmod 000 not reliable on Windows")
def test_unreadable_file_behavior(tmp_path: Path):
    root = tmp_path / "repo"
    root.mkdir()
    secret = root / "secret.txt"
    secret.write_text("v1")
    
    # Record
    manifest = create_manifest(root)
    
    # Make unreadable
    secret.chmod(0o000)
    
    try:
        # Check diff
        diff = diff_manifest(manifest, root)
        
        # It should be in 'unreadable', NOT 'removed'
        assert "secret.txt" in diff["unreadable"]
        assert "secret.txt" not in diff["removed"]
        
    finally:
        # Restore permissions so cleanup works
        secret.chmod(0o644)
