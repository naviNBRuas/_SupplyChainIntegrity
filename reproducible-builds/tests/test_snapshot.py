import json
import shutil
import tempfile
import unittest
from pathlib import Path
from reproducible_builds.snapshot import (
    create_snapshot,
    diff_snapshots,
    save_snapshot,
    load_snapshot,
    FileRecord,
    BuildSnapshot
)

class TestSnapshot(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.root = Path(self.test_dir)
        
        # Create some dummy files
        (self.root / "file1.txt").write_text("content1")
        (self.root / "subdir").mkdir()
        (self.root / "subdir" / "file2.txt").write_text("content2")
        (self.root / "ignored.log").write_text("log")
        (self.root / "subdir" / "ignored_sub.tmp").write_text("tmp")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_create_snapshot_basics(self):
        snap = create_snapshot(self.root, ignores=[])
        files = {f.path: f.sha256 for f in snap.files}
        
        self.assertIn("file1.txt", files)
        self.assertIn("subdir/file2.txt", files)
        self.assertIn("ignored.log", files)
        self.assertEqual(len(files), 4)

    def test_create_snapshot_ignores(self):
        # Current implementation limitation: it splits path parts.
        # So "ignored.log" works if we pass "ignored.log".
        # But "*.log" might not work yet.
        snap = create_snapshot(self.root, ignores=["ignored.log", "ignored_sub.tmp"])
        files = {f.path for f in snap.files}
        
        self.assertIn("file1.txt", files)
        self.assertNotIn("ignored.log", files)
        self.assertNotIn("subdir/ignored_sub.tmp", files)

    def test_diff_snapshots(self):
        snap1 = create_snapshot(self.root)
        
        # Modify state
        (self.root / "file1.txt").write_text("changed content")
        (self.root / "new.txt").write_text("new")
        (self.root / "subdir" / "file2.txt").unlink()
        
        snap2 = create_snapshot(self.root)
        
        diff = diff_snapshots(snap1, snap2)
        
        self.assertEqual(diff.added, {"new.txt"})
        self.assertEqual(diff.removed, {"subdir/file2.txt"})
        self.assertEqual(diff.changed, {"file1.txt"})

    def test_serialization(self):
        snap = create_snapshot(self.root)
        json_str = snap.to_json()
        snap_loaded = BuildSnapshot.from_json(json_str)
        
        self.assertEqual(snap.root, snap_loaded.root)
        # created_at might have slight precision differences if not careful, 
        # but from_json loads it directly.
        self.assertEqual(snap.created_at, snap_loaded.created_at)
        self.assertEqual(len(snap.files), len(snap_loaded.files))
        self.assertEqual(snap.files[0].path, snap_loaded.files[0].path)

    def test_save_load_file(self):
        snap = create_snapshot(self.root)
        out_path = self.root / "snap.json"
        save_snapshot(snap, out_path)
        
        loaded = load_snapshot(out_path)
        self.assertEqual(len(snap.files), len(loaded.files))

if __name__ == "__main__":
    unittest.main()
