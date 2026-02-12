import json
import pytest
from click.testing import CliRunner
from dependency_verifier.cli import cli, main

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Dependency verification CLI" in result.output

def test_verify_command_success(tmp_path):
    # Setup artifacts
    art = tmp_path / "artifact.tgz"
    art.write_bytes(b"content")
    import hashlib
    sha = hashlib.sha256(b"content").hexdigest()
    
    sbom_file = tmp_path / "sbom.json"
    sbom_data = {
        "dependencies": [
            {
                "name": "pkg",
                "version": "1.0",
                "path": "artifact.tgz",
                "sha256": sha
            }
        ]
    }
    sbom_file.write_text(json.dumps(sbom_data))
    
    runner = CliRunner()
    result = runner.invoke(cli, ["verify", str(sbom_file), "--base-dir", str(tmp_path)])
    
    assert result.exit_code == 0
    assert "All 1 dependencies verified" in result.output
    assert "[OK]" in result.output

def test_verify_command_failure(tmp_path):
    sbom_file = tmp_path / "sbom.json"
    sbom_data = {
        "dependencies": [
            {
                "name": "pkg",
                "version": "1.0",
                "path": "missing.tgz",
                "sha256": "a"*64
            }
        ]
    }
    sbom_file.write_text(json.dumps(sbom_data))
    
    runner = CliRunner()
    result = runner.invoke(cli, ["verify", str(sbom_file), "--base-dir", str(tmp_path)])
    
    assert result.exit_code != 0
    assert "1/1 dependencies failed verification" in result.output
    assert "[FAIL]" in result.output

def test_verify_invalid_sbom_json(tmp_path):
    sbom_file = tmp_path / "bad.json"
    sbom_file.write_text("{ invalid json")
    
    runner = CliRunner()
    result = runner.invoke(cli, ["verify", str(sbom_file)])
    
    assert result.exit_code != 0
    assert "Invalid SBOM format" in result.output

def test_cli_json_output(tmp_path):
    runner = CliRunner()
    
    # Create dummy artifact
    artifact = tmp_path / "artifact.tgz"
    artifact.write_bytes(b"content")
    
    import hashlib
    digest = hashlib.sha256(b"content").hexdigest()
    
    sbom_data = {
        "dependencies": [
            {
                "name": "dep1",
                "version": "1.0",
                "path": "artifact.tgz",
                "sha256": digest
            }
        ]
    }
    sbom_file = tmp_path / "sbom.json"
    sbom_file.write_text(json.dumps(sbom_data))
    
    result = runner.invoke(cli, ["verify", str(sbom_file), "--base-dir", str(tmp_path), "--json"])
    assert result.exit_code == 0
    
    data = json.loads(result.output)
    assert data["summary"]["total"] == 1
    assert data["summary"]["failures"] == 0
    assert data["results"][0]["status"] == "ok"

def test_cli_json_output_failure(tmp_path):
    runner = CliRunner()
    
    sbom_data = {
        "dependencies": [
            {
                "name": "dep1",
                "version": "1.0",
                "path": "missing.tgz",
                "sha256": "a"*64
            }
        ]
    }
    sbom_file = tmp_path / "sbom.json"
    sbom_file.write_text(json.dumps(sbom_data))
    
    result = runner.invoke(cli, ["verify", str(sbom_file), "--base-dir", str(tmp_path), "--json"])
    assert result.exit_code != 0
    
    data = json.loads(result.output)
    assert data["summary"]["total"] == 1
    assert data["summary"]["failures"] == 1
    assert data["results"][0]["status"] == "fail"