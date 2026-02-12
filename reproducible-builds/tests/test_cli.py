import shutil
import tempfile
import unittest
import json
from pathlib import Path
from click.testing import CliRunner
from reproducible_builds.cli import cli
from reproducible_builds.snapshot import create_snapshot, save_snapshot

class TestCli(unittest.TestCase):
    def setUp(self):
        self.runner = CliRunner()
        self.test_dir = tempfile.mkdtemp()
        self.root = Path(self.test_dir)
        
        # Create a sample project
        (self.root / "src").mkdir()
        (self.root / "src" / "main.py").write_text("print('hello')")
        (self.root / "README.md").write_text("# Test")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_snapshot_command(self):
        out_file = self.root / "snap.json"
        result = self.runner.invoke(cli, ["snapshot", str(self.root), "--out", str(out_file)])
        
        self.assertEqual(result.exit_code, 0)
        self.assertTrue(out_file.exists())
        self.assertIn("Snapshot created", result.output)
        
        # Verify content
        with open(out_file) as f:
            data = json.load(f)
            self.assertEqual(len(data["files"]), 2)

    def test_snapshot_command_ignore(self):
        out_file = self.root / "snap.json"
        # Ignore *.md
        result = self.runner.invoke(cli, ["snapshot", str(self.root), "--out", str(out_file), "--ignore", "*.md"])
        
        self.assertEqual(result.exit_code, 0)
        with open(out_file) as f:
            data = json.load(f)
            files = {r["path"] for r in data["files"]}
            self.assertIn("src/main.py", files)
            self.assertNotIn("README.md", files)

    def test_compare_command_match(self):
        # Create two identical snapshots
        snap = create_snapshot(self.root)
        save_snapshot(snap, self.root / "snap_a.json")
        save_snapshot(snap, self.root / "snap_b.json")
        
        result = self.runner.invoke(cli, ["compare", str(self.root / "snap_a.json"), str(self.root / "snap_b.json")])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Snapshots match", result.output)

    def test_compare_command_mismatch(self):
        # Create base snapshot
        snap1 = create_snapshot(self.root)
        save_snapshot(snap1, self.root / "snap_a.json")
        
        # Modify and snapshot again
        (self.root / "src" / "main.py").write_text("print('changed')")
        snap2 = create_snapshot(self.root)
        save_snapshot(snap2, self.root / "snap_b.json")
        
        result = self.runner.invoke(cli, ["compare", str(self.root / "snap_a.json"), str(self.root / "snap_b.json")])
        self.assertEqual(result.exit_code, 1)
        self.assertIn("Differences detected", result.output)
        self.assertIn("Changed", result.output)
        self.assertIn("src/main.py", result.output)

    def test_snapshot_missing_root(self):
        result = self.runner.invoke(cli, ["snapshot", "/non/existent/path", "--out", "out.json"])
        self.assertNotEqual(result.exit_code, 0)
        # Click handles path validation before our code if type=click.Path(exists=True)
        # So we expect a Usage error or similar

if __name__ == "__main__":
    unittest.main()
