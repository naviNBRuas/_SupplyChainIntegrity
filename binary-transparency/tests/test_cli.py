import unittest
import tests.mock_setup # Mock dependencies first
from click.testing import CliRunner
from unittest.mock import MagicMock, patch
from binary_transparency.cli import cli
import sys

class TestCli(unittest.TestCase):
    def setUp(self):
        self.runner = CliRunner()
        self.ledger_patcher = patch("binary_transparency.cli.BinaryLedger")
        self.mock_ledger = self.ledger_patcher.start()
        
        # Access the mocked module directly
        self.mock_models = sys.modules["transparency_log.models"]
        # Reset the mock to ensure clean state for each test
        self.mock_models.InclusionProof.reset_mock()

    def tearDown(self):
        self.ledger_patcher.stop()

    def test_cli_publish(self):
        ledger_instance = self.mock_ledger.return_value
        ledger_instance.publish.return_value.index = 5
        ledger_instance.root.return_value = "new_root"
        
        result = self.runner.invoke(cli, ["publish", "/tmp", "sha256:digest123", "--meta", '{"foo":"bar"}'])
        
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Published index=5", result.output)
        self.assertIn("Root: new_root", result.output)
        ledger_instance.publish.assert_called_once_with("sha256:digest123", metadata={"foo": "bar"})

    def test_cli_proof(self):
        ledger_instance = self.mock_ledger.return_value
        mock_proof = MagicMock()
        mock_proof.to_json.return_value = '{"proof": "data"}'
        ledger_instance.proof.return_value = mock_proof
        
        result = self.runner.invoke(cli, ["proof", "/tmp", "10"])
        
        self.assertEqual(result.exit_code, 0)
        self.assertIn('{"proof": "data"}', result.output)
        ledger_instance.proof.assert_called_once_with(10)

    def test_cli_verify_success(self):
        ledger_instance = self.mock_ledger.return_value
        ledger_instance.verify.return_value = True
        
        # Configure the mock InclusionProof
        mock_proof_obj = MagicMock()
        self.mock_models.InclusionProof.from_json.return_value = mock_proof_obj
        
        result = self.runner.invoke(cli, ["verify", "/tmp", '{"proof": "json"}'])
        
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Verification succeeded", result.output)
        self.mock_models.InclusionProof.from_json.assert_called_once_with('{"proof": "json"}')
        ledger_instance.verify.assert_called_once_with(mock_proof_obj)

    def test_cli_verify_failure(self):
        ledger_instance = self.mock_ledger.return_value
        ledger_instance.verify.return_value = False
        
        result = self.runner.invoke(cli, ["verify", "/tmp", '{"proof": "json"}'])
        
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Verification failed", result.output)
