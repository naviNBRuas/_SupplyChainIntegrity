import unittest
import tests.mock_setup # Mock dependencies first
from unittest.mock import MagicMock, patch
from pathlib import Path
from binary_transparency.ledger import BinaryLedger, BinaryTransparencyError

class TestLedger(unittest.TestCase):
    def setUp(self):
        self.patcher = patch("binary_transparency.ledger.TransparencyLog")
        self.mock_log_class = self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_ledger_init(self):
        root = Path("/tmp/ledger")
        ledger = BinaryLedger(root)
        self.mock_log_class.assert_called_once_with(root)
        self.assertEqual(ledger.log, self.mock_log_class.return_value)

    def test_ledger_publish_error(self):
        ledger = BinaryLedger(Path("/tmp"))
        ledger.log.append.side_effect = Exception("Storage failed")
        
        with self.assertRaisesRegex(BinaryTransparencyError, "Failed to publish artifact: Storage failed"):
            ledger.publish("sha256:123")

    def test_ledger_publish(self):
        ledger = BinaryLedger(Path("/tmp"))
        digest = "sha256:1234"
        metadata = {"version": "1.0"}
        
        ledger.publish(digest, metadata)
        
        ledger.log.append.assert_called_once_with({
            "digest": digest,
            "metadata": metadata
        })

    def test_ledger_publish_no_metadata(self):
        ledger = BinaryLedger(Path("/tmp"))
        digest = "sha256:1234"
        
        ledger.publish(digest)
        
        ledger.log.append.assert_called_once_with({
            "digest": digest,
            "metadata": {}
        })

    def test_ledger_publish_invalid_digest(self):
        ledger = BinaryLedger(Path("/tmp"))
        with self.assertRaises(ValueError):
            ledger.publish("")
        with self.assertRaises(ValueError):
            ledger.publish(None) # type: ignore
        with self.assertRaises(ValueError):
            ledger.publish("invalid_format_no_colon")

    def test_ledger_root_error(self):
        ledger = BinaryLedger(Path("/tmp"))
        ledger.log.root.side_effect = Exception("Root error")
        with self.assertRaisesRegex(BinaryTransparencyError, "Failed to get root: Root error"):
            ledger.root()

    def test_ledger_proof_error(self):
        ledger = BinaryLedger(Path("/tmp"))
        ledger.log.get_proof.side_effect = Exception("Proof error")
        with self.assertRaisesRegex(BinaryTransparencyError, "Failed to get proof for index 1: Proof error"):
            ledger.proof(1)

    def test_ledger_verify_error(self):
        # Verify catches exception and returns False
        ledger = BinaryLedger(Path("/tmp"))
        ledger.log.verify.side_effect = Exception("Verify error")
        self.assertFalse(ledger.verify(MagicMock()))

    def test_ledger_root(self):
        ledger = BinaryLedger(Path("/tmp"))
        ledger.log.root.return_value = "root_hash"
        self.assertEqual(ledger.root(), "root_hash")

    def test_ledger_proof(self):
        ledger = BinaryLedger(Path("/tmp"))
        ledger.log.get_proof.return_value = "proof_obj"
        self.assertEqual(ledger.proof(1), "proof_obj")
        ledger.log.get_proof.assert_called_once_with(1)

    def test_ledger_verify(self):
        ledger = BinaryLedger(Path("/tmp"))
        ledger.log.verify.return_value = True
        proof = MagicMock()
        self.assertTrue(ledger.verify(proof))
        ledger.log.verify.assert_called_once_with(proof)
