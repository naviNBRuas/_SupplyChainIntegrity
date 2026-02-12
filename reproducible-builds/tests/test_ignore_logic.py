import shutil
import tempfile
import unittest
from pathlib import Path
from reproducible_builds.snapshot import create_snapshot

class TestIgnoreLogic(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.root = Path(self.test_dir)
        
        # Structure:
        # root/
        #   keep.txt
        #   ignore.log
        #   sub/
        #     keep.py
        #     ignore.pyc
        #     deep/
        #       stuff.tmp
        
        (self.root / "keep.txt").write_text("keep")
        (self.root / "ignore.log").write_text("ignore")
        
        (self.root / "sub").mkdir()
        (self.root / "sub" / "keep.py").write_text("keep")
        (self.root / "sub" / "ignore.pyc").write_text("ignore")
        
        (self.root / "sub" / "deep").mkdir()
        (self.root / "sub" / "deep" / "stuff.tmp").write_text("ignore")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_glob_ignores(self):
        # We expect standard globbing to work
        ignores = ["*.log", "*.pyc", "*.tmp"]
        snap = create_snapshot(self.root, ignores=ignores)
        files = {f.path for f in snap.files}
        
        self.assertIn("keep.txt", files)
        self.assertIn("sub/keep.py", files)
        
        # These should be ignored
        self.assertNotIn("ignore.log", files, "Failed to ignore *.log")
        self.assertNotIn("sub/ignore.pyc", files, "Failed to ignore *.pyc in subdir")
        self.assertNotIn("sub/deep/stuff.tmp", files, "Failed to ignore *.tmp in deep subdir")

if __name__ == "__main__":
    unittest.main()
