import sys
import unittest
from unittest.mock import MagicMock, patch
from pathlib import Path
import json

# Create the mock module
mock_prov = MagicMock()
# Assign it to sys.modules so imports find it
sys.modules["provenance_aggregator"] = mock_prov
sys.modules["provenance_aggregator.store"] = mock_prov

# Now we can import our modules
from audit_reporting.report import build_report_data, render_html
from audit_reporting.cli import main
from click.testing import CliRunner

class TestAuditReporting(unittest.TestCase):
    def setUp(self):
        # Configure the mock store behavior
        self.mock_store = MagicMock()
        self.mock_bundle = MagicMock()
        self.mock_bundle.artifact_digest = "sha256:123456"
        self.mock_bundle.signature_envelope = "sig"
        self.mock_bundle.attestation = "att"
        self.mock_bundle.sbom = None
        self.mock_bundle.transparency_proof = None
        self.mock_bundle.vulnerabilities = ["CVE-2023-1234"]

        self.mock_store.list.return_value = ["artifact-1"]
        self.mock_store.get.return_value = self.mock_bundle
        
        # IMPORTANT: Wire up the Mock EvidenceStore to return our configured mock_store
        # This mocks the constructor: EvidenceStore(path) -> self.mock_store
        mock_prov.EvidenceStore.return_value = self.mock_store

    def test_build_report_data(self):
        report = build_report_data(self.mock_store)
        self.assertIn("generated_at", report)
        self.assertEqual(len(report["artifacts"]), 1)
        art = report["artifacts"][0]
        self.assertEqual(art["artifact_id"], "artifact-1")
        self.assertTrue(art["has_signature"])
        self.assertFalse(art["has_sbom"])
        self.assertEqual(art["vulnerabilities"], ["CVE-2023-1234"])

    def test_build_report_data_error_handling(self):
        # Simulate an error during retrieval
        self.mock_store.get.side_effect = Exception("Read error")
        report = build_report_data(self.mock_store)
        # Should return empty artifacts list or partial
        self.assertEqual(len(report["artifacts"]), 0)

    def test_render_html(self):
        data = {
            "generated_at": "2023-01-01T00:00:00Z",
            "artifacts": [{
                "artifact_id": "test-art",
                "digest": "sha256:abc",
                "has_signature": True,
                "has_attestation": False,
                "has_sbom": True,
                "has_transparency": False,
                "vulnerabilities": []
            }]
        }
        html_out = render_html(data)
        self.assertIn("<html", html_out)
        self.assertIn("test-art", html_out)
        self.assertIn("✅", html_out) # Signature
        self.assertIn("❌", html_out) # Attestation

    def test_cli_json(self):
        # We don't need to patch audit_reporting.cli.EvidenceStore because imports are intercepted by sys.modules
        runner = CliRunner()
        with runner.isolated_filesystem():
            Path("store").mkdir()
            result = runner.invoke(main, ["store", "--format", "json"])
            if result.exit_code != 0:
                print(result.output)
            self.assertEqual(result.exit_code, 0)
            data = json.loads(result.output)
            self.assertEqual(data["artifacts"][0]["artifact_id"], "artifact-1")

    def test_cli_html_file(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            Path("store").mkdir()
            result = runner.invoke(main, ["store", "--format", "html", "--out", "report.html"])
            if result.exit_code != 0:
                print(result.output)
            self.assertEqual(result.exit_code, 0)
            self.assertTrue(Path("report.html").exists())
            content = Path("report.html").read_text()
            self.assertIn("<!DOCTYPE html>", content)

if __name__ == "__main__":
    unittest.main()