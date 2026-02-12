import pytest
from click.testing import CliRunner
from key_management.cli import cli
from pathlib import Path

@pytest.fixture
def runner():
    return CliRunner()

def test_keygen(runner, tmp_path):
    result = runner.invoke(cli, ["keygen", str(tmp_path), "--key-id", "test-cli"])
    assert result.exit_code == 0
    assert "Created key test-cli" in result.output
    assert (tmp_path / "test-cli.key").exists()

def test_sign(runner, tmp_path):
    # Setup key first
    runner.invoke(cli, ["keygen", str(tmp_path), "--key-id", "test-cli"])
    
    result = runner.invoke(cli, ["sign", str(tmp_path), "test-cli", "hello"])
    assert result.exit_code == 0
    assert result.output.strip() # Should be base64 string

def test_public(runner, tmp_path):
    runner.invoke(cli, ["keygen", str(tmp_path), "--key-id", "test-cli"])
    
    result = runner.invoke(cli, ["public", str(tmp_path), "test-cli"])
    assert result.exit_code == 0
    assert "BEGIN PUBLIC KEY" in result.output

def test_sign_missing_key(runner, tmp_path):
    result = runner.invoke(cli, ["sign", str(tmp_path), "missing-key", "hello"])
    assert result.exit_code != 0
    assert "Error: Key missing-key not found" in result.output

def test_public_missing_key(runner, tmp_path):
    result = runner.invoke(cli, ["public", str(tmp_path), "missing-key"])
    assert result.exit_code != 0
    assert "Error: Key missing-key not found" in result.output
