import unittest
import tempfile
import shutil
from pathlib import Path
from secrets_config_hygiene.scanner import Scanner

class TestScanner(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp())
        
    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_scan_dir(self):
        # Create a file with a secret
        (self.test_dir / "secret.py").write_text("key = 'AKIAIOSFODNN7EXAMPLE'")
        # Create a clean file
        (self.test_dir / "clean.py").write_text("print('hello')")
        
        scanner = Scanner()
        findings = scanner.scan(self.test_dir)
        
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].kind, "aws_access_key")
        self.assertIn("secret.py", findings[0].path)

    def test_ignores(self):
        (self.test_dir / "ignore_me.py").write_text("key = 'AKIAIOSFODNN7EXAMPLE'")
        
        scanner = Scanner(ignores=["ignore_me.py"])
        findings = scanner.scan(self.test_dir)
        self.assertEqual(len(findings), 0)

    def test_ignore_dir(self):
        d = self.test_dir / "node_modules"
        d.mkdir()
        (d / "bad.js").write_text("token = 'abcdef1234567890abcdef1234567890'")
        
        scanner = Scanner() # node_modules is default ignore
        findings = scanner.scan(self.test_dir)
        self.assertEqual(len(findings), 0)

    def test_binary_file(self):
        # Create a "binary" file with a null byte
        (self.test_dir / "image.png").write_bytes(b"some content \0 more content")
        # Even if it looks like a secret in the text parts
        (self.test_dir / "fake_binary.bin").write_bytes(b"key = 'AKIAIOSFODNN7EXAMPLE' \0")
        
        scanner = Scanner()
        findings = scanner.scan(self.test_dir)
        # Should be ignored due to is_binary check
        self.assertEqual(len(findings), 0)
