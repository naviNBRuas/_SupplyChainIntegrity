import unittest
from pathlib import Path
from secrets_config_hygiene.detectors.secrets import SecretDetector
from secrets_config_hygiene.detectors.config import ConfigDetector

class TestSecretDetector(unittest.TestCase):
    def setUp(self):
        self.detector = SecretDetector()

    def test_aws_access_key(self):
        content = "aws_key = 'AKIAIOSFODNN7EXAMPLE'"
        findings = self.detector.check(Path("foo.py"), content)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].kind, "aws_access_key")
        self.assertEqual(findings[0].line_number, 1)

    def test_generic_token(self):
        content = "my_token = 'abcdef1234567890abcdef1234567890'"
        findings = self.detector.check(Path("config.yaml"), content)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].kind, "generic_token")

    def test_no_secret(self):
        content = "just some variable = 123"
        findings = self.detector.check(Path("foo.py"), content)
        self.assertEqual(len(findings), 0)

class TestConfigDetector(unittest.TestCase):
    def setUp(self):
        self.detector = ConfigDetector()

    def test_requirements_unpinned(self):
        content = "flask\nrequests==2.0.0"
        findings = self.detector.check(Path("requirements.txt"), content)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].kind, "unpinned_dependency")
        self.assertEqual(findings[0].line_number, 1) # 'flask' is line 1

    def test_requirements_pinned(self):
        content = "flask==2.0.1\nrequests==2.0.0"
        findings = self.detector.check(Path("requirements.txt"), content)
        self.assertEqual(len(findings), 0)

    def test_requirements_inline_comment(self):
        content = "flask==2.0.1 # This is fine\nrequests # This is bad"
        findings = self.detector.check(Path("requirements.txt"), content)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].kind, "unpinned_dependency")
        self.assertEqual(findings[0].line_number, 2)

    def test_pyproject_missing_desc(self):
        content = "[project]\nname = 'foo'"
        findings = self.detector.check(Path("pyproject.toml"), content)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].kind, "missing_metadata")

    def test_pyproject_valid(self):
        content = "[project]\nname = 'foo'\ndescription = 'bar'"
        findings = self.detector.check(Path("pyproject.toml"), content)
        self.assertEqual(len(findings), 0)
