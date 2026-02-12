"""Tests for the CLI interface."""
import json

from click.testing import CliRunner
from build_attestation.cli import cli

def test_cli_keygen(tmp_path):
    """Test keygen command."""
    runner = CliRunner()
    priv_path = tmp_path / "priv.pem"
    pub_path = tmp_path / "pub.pem"
    
    result = runner.invoke(cli, ["keygen", "--private-out", str(priv_path), "--public-out", str(pub_path)])
    
    assert result.exit_code == 0
    assert priv_path.exists()
    assert pub_path.exists()
    assert "Wrote private key" in result.output

def test_cli_attest_and_verify(tmp_path):
    """Test full flow: keygen -> attest -> verify."""
    runner = CliRunner()
    
    # 1. Keygen
    priv_path = tmp_path / "priv.pem"
    pub_path = tmp_path / "pub.pem"
    runner.invoke(cli, ["keygen", "--private-out", str(priv_path), "--public-out", str(pub_path)])
    
    # 2. Attest
    artifact = tmp_path / "artifact.bin"
    artifact.write_bytes(b"some content")
    attestation_path = tmp_path / "attestation.json"
    
    result_attest = runner.invoke(cli, [
        "attest", str(artifact),
        "--builder-id", "test-builder",
        "--build-type", "binary",
        "--build-id", "123",
        "--material", "src/main.c",
        "--env", "CC=gcc",
        "--private-key", str(priv_path),
        "--out", str(attestation_path)
    ])
    
    assert result_attest.exit_code == 0
    assert attestation_path.exists()
    assert "Attested artifact SHA256=" in result_attest.output
    
    # Verify content
    data = json.loads(attestation_path.read_text())
    assert data["metadata"]["builder_id"] == "test-builder"
    assert data["metadata"]["environment"]["CC"] == "gcc"
    
    # 3. Verify
    result_verify = runner.invoke(cli, ["verify", str(attestation_path), "--public-key", str(pub_path)])
    assert result_verify.exit_code == 0
    assert "Verification succeeded" in result_verify.output

def test_cli_attest_invalid_env(tmp_path):
    """Test attest fails with invalid env format."""
    runner = CliRunner()
    artifact = tmp_path / "artifact.bin"
    artifact.write_bytes(b"content")
    priv_path = tmp_path / "priv.pem"
    priv_path.write_text("fake key") # Won't be used due to early validation failure or error
    
    result = runner.invoke(cli, [
        "attest", str(artifact),
        "--builder-id", "id",
        "--build-type", "type",
        "--env", "INVALID_ENV",
        "--private-key", str(priv_path),
        "--out", str(tmp_path / "out.json")
    ])
    
    assert result.exit_code != 0
    assert "Invalid env entry" in str(result.exception) or "Invalid env entry" in result.output

def test_cli_verify_fail(tmp_path):
    """Test verify fails for bad signature."""
    runner = CliRunner()
    
    # Generate valid keys
    priv_path = tmp_path / "priv.pem"
    pub_path = tmp_path / "pub.pem"
    runner.invoke(cli, ["keygen", "--private-out", str(priv_path), "--public-out", str(pub_path)])
    
    # Create valid attestation
    artifact = tmp_path / "artifact.bin"
    artifact.write_bytes(b"content")
    attestation_path = tmp_path / "attestation.json"
    runner.invoke(cli, [
        "attest", str(artifact),
        "--builder-id", "id", "--build-type", "type",
        "--private-key", str(priv_path), "--out", str(attestation_path)
    ])
    
    # Tamper with it
    data = json.loads(attestation_path.read_text())
    data["subject_digest"] = "a" * 64 # Changed digest
    attestation_path.write_text(json.dumps(data))
    
    result = runner.invoke(cli, ["verify", str(attestation_path), "--public-key", str(pub_path)])
    
    assert result.exit_code != 0
    assert "Verification failed" in str(result.exception) or "Verification failed" in result.output
