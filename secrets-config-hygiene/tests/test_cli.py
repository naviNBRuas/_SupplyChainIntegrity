import unittest
import tempfile
import shutil
from pathlib import Path
from click.testing import CliRunner
from secrets_config_hygiene.cli import main

class TestCLI(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp())
        self.runner = CliRunner()

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_cli_clean(self):
        (self.test_dir / "clean.py").write_text("print('hello')")
        result = self.runner.invoke(main, [str(self.test_dir)])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("No issues found", result.output)

    def test_cli_dirty(self):
        (self.test_dir / "secret.py").write_text("key = 'AKIAIOSFODNN7EXAMPLE'")
        result = self.runner.invoke(main, [str(self.test_dir)])
        self.assertEqual(result.exit_code, 1)
        self.assertIn("Found 1 issues", result.output)
        self.assertIn("aws_access_key", result.output)

    def test_cli_json(self):
        (self.test_dir / "secret.py").write_text("key = 'AKIAIOSFODNN7EXAMPLE'")
        result = self.runner.invoke(main, [str(self.test_dir), "--json"])
        self.assertEqual(result.exit_code, 1)
        self.assertIn('"kind": "aws_access_key"', result.output)

    def test_cli_allowlist(self):
        (self.test_dir / "secret.py").write_text("key = 'AKIAIOSFODNN7EXAMPLE'")
        allowlist = self.test_dir / "allow.txt"
        allowlist.write_text("secret.py")
        
        result = self.runner.invoke(main, [str(self.test_dir), "--allowlist", str(allowlist)])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("No issues found", result.output)
