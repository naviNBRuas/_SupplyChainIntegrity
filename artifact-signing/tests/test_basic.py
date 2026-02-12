
import os
import json
import tempfile
import unittest
from pathlib import Path
from click.testing import CliRunner
from artifact_signing.cli import cli, load_envelope

class TestArtifactSigning(unittest.TestCase):
    def setUp(self):
        self.runner = CliRunner()
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp_dir.name)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_end_to_end(self):
        # 1. Keygen
        priv_key = self.tmp_path / "private.pem"
        pub_key = self.tmp_path / "public.pem"
        result = self.runner.invoke(cli, ["keygen", "--private-out", str(priv_key), "--public-out", str(pub_key)])
        self.assertEqual(result.exit_code, 0)
        self.assertTrue(priv_key.exists())
        self.assertTrue(pub_key.exists())

        # 2. Create Artifact
        artifact = self.tmp_path / "my_artifact.bin"
        artifact.write_bytes(b"hello world")

        # 3. Sign
        signature_file = self.tmp_path / "artifact.sig"
        result = self.runner.invoke(cli, [
            "sign", 
            str(artifact), 
            "--private-key", str(priv_key), 
            "--out", str(signature_file),
            "--key-id", "test-key-1"
        ])
        self.assertEqual(result.exit_code, 0)
        self.assertTrue(signature_file.exists())

        # Verify envelope content
        envelope = load_envelope(signature_file)
        self.assertEqual(envelope.key_id, "test-key-1")
        # SHA256 of "hello world"
        # echo -n "hello world" | sha256sum -> b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9
        self.assertEqual(envelope.artifact_digest, "b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9")

        # 4. Verify
        result = self.runner.invoke(cli, [
            "verify", 
            str(artifact), 
            str(signature_file), 
            "--public-key", str(pub_key)
        ])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Verification succeeded", result.output)

    def test_sign_empty_file(self):
        priv_key = self.tmp_path / "private.pem"
        pub_key = self.tmp_path / "public.pem"
        self.runner.invoke(cli, ["keygen", "--private-out", str(priv_key), "--public-out", str(pub_key)])
        
        artifact = self.tmp_path / "empty.bin"
        artifact.write_bytes(b"")
        
        sig_file = self.tmp_path / "empty.sig"
        result = self.runner.invoke(cli, ["sign", str(artifact), "--private-key", str(priv_key), "--out", str(sig_file)])
        self.assertEqual(result.exit_code, 0)
        
        result = self.runner.invoke(cli, ["verify", str(artifact), str(sig_file), "--public-key", str(pub_key)])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Verification succeeded", result.output)

    def test_invalid_key_format(self):
        # Create a "key" that is just random text
        bad_key = self.tmp_path / "bad.pem"
        bad_key.write_text("this is not a pem key")
        
        artifact = self.tmp_path / "data.bin"
        artifact.write_bytes(b"data")
        
        sig_file = self.tmp_path / "data.sig"
        
        # Sign should fail (likely with ValueError or similar from cryptography)
        result = self.runner.invoke(cli, ["sign", str(artifact), "--private-key", str(bad_key), "--out", str(sig_file)])
        self.assertNotEqual(result.exit_code, 0)

    def test_invalid_envelope_format(self):
        priv_key = self.tmp_path / "private.pem"
        pub_key = self.tmp_path / "public.pem"
        self.runner.invoke(cli, ["keygen", "--private-out", str(priv_key), "--public-out", str(pub_key)])
        
        artifact = self.tmp_path / "data.bin"
        artifact.write_bytes(b"data")
        
        # Create a malformed envelope file
        bad_sig = self.tmp_path / "bad.sig"
        bad_sig.write_text("{ not json }")
        
        result = self.runner.invoke(cli, ["verify", str(artifact), str(bad_sig), "--public-key", str(pub_key)])
        self.assertNotEqual(result.exit_code, 0)
        # Pydantic or JSON decode error


    def test_verify_fail_tampered_artifact(self):
        # Setup keys and artifact
        priv_key = self.tmp_path / "private.pem"
        pub_key = self.tmp_path / "public.pem"
        self.runner.invoke(cli, ["keygen", "--private-out", str(priv_key), "--public-out", str(pub_key)])
        
        artifact = self.tmp_path / "artifact.bin"
        artifact.write_bytes(b"original content")
        
        sig_file = self.tmp_path / "artifact.sig"
        self.runner.invoke(cli, ["sign", str(artifact), "--private-key", str(priv_key), "--out", str(sig_file)])

        # Tamper with artifact
        artifact.write_bytes(b"tampered content")

        # Verify should fail
        result = self.runner.invoke(cli, [
            "verify", 
            str(artifact), 
            str(sig_file), 
            "--public-key", str(pub_key)
        ])
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Artifact digest mismatch", result.output)

    def test_verify_fail_tampered_signature(self):
        # Setup keys and artifact
        priv_key = self.tmp_path / "private.pem"
        pub_key = self.tmp_path / "public.pem"
        self.runner.invoke(cli, ["keygen", "--private-out", str(priv_key), "--public-out", str(pub_key)])
        
        artifact = self.tmp_path / "artifact.bin"
        artifact.write_bytes(b"content")
        
        sig_file = self.tmp_path / "artifact.sig"
        self.runner.invoke(cli, ["sign", str(artifact), "--private-key", str(priv_key), "--out", str(sig_file)])

        # Tamper with envelope payload (e.g. issued_at) but keep signature
        envelope = load_envelope(sig_file)
        envelope.issued_at += 100 
        
        # Rewrite envelope
        with open(sig_file, "w") as f:
            f.write(json.dumps(envelope.model_dump(mode='json'), sort_keys=True, separators=(",", ":")))

        # Verify should fail with Signature verification failed
        result = self.runner.invoke(cli, [
            "verify", 
            str(artifact), 
            str(sig_file), 
            "--public-key", str(pub_key)
        ])
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Signature verification failed", result.output)

    def test_verify_fail_wrong_key(self):
        # Keypair 1
        priv1 = self.tmp_path / "priv1.pem"
        pub1 = self.tmp_path / "pub1.pem"
        self.runner.invoke(cli, ["keygen", "--private-out", str(priv1), "--public-out", str(pub1)])

        # Keypair 2
        priv2 = self.tmp_path / "priv2.pem"
        pub2 = self.tmp_path / "pub2.pem"
        self.runner.invoke(cli, ["keygen", "--private-out", str(priv2), "--public-out", str(pub2)])

        artifact = self.tmp_path / "data.bin"
        artifact.write_bytes(b"data")
        
        sig_file = self.tmp_path / "data.sig"
        # Sign with Key 1
        self.runner.invoke(cli, ["sign", str(artifact), "--private-key", str(priv1), "--out", str(sig_file)])

        # Verify with Key 2
        result = self.runner.invoke(cli, [
            "verify", 
            str(artifact), 
            str(sig_file), 
            "--public-key", str(pub2)
        ])
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Signature verification failed", result.output)

if __name__ == "__main__":
    unittest.main()
