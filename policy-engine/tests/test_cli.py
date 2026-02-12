"""Tests for the CLI module."""
import json
from pathlib import Path
from click.testing import CliRunner
from policy_engine.cli import main
from policy_engine.models import Policy, Rule

def test_cli_allow(tmp_path):
    """Test CLI with a passing policy."""
    runner = CliRunner()
    
    policy = {
        "name": "test-policy",
        "version": "1.0",
        "rules": [
            {"name": "sig", "kind": "require_signature"}
        ]
    }
    policy_file = tmp_path / "policy.json"
    policy_file.write_text(json.dumps(policy))
    
    ctx = {
        "signature_envelope": {"digest": "abc"}
    }
    ctx_file = tmp_path / "context.json"
    ctx_file.write_text(json.dumps(ctx))
    
    result = runner.invoke(main, ["--policy", str(policy_file), "--ctx", str(ctx_file)])
    
    assert result.exit_code == 0
    output = json.loads(result.output)
    assert output["allow"] is True

def test_cli_deny(tmp_path):
    """Test CLI with a failing policy."""
    runner = CliRunner()
    
    policy = {
        "name": "test-policy",
        "version": "1.0",
        "rules": [
            {"name": "sig", "kind": "require_signature"}
        ]
    }
    policy_file = tmp_path / "policy.json"
    policy_file.write_text(json.dumps(policy))
    
    ctx = {}  # Missing signature
    ctx_file = tmp_path / "context.json"
    ctx_file.write_text(json.dumps(ctx))
    
    result = runner.invoke(main, ["--policy", str(policy_file), "--ctx", str(ctx_file)])
    
    assert result.exit_code != 0
    assert "Policy denied" in result.output

def test_cli_invalid_policy(tmp_path):
    """Test CLI with invalid policy file."""
    runner = CliRunner()
    
    policy_file = tmp_path / "policy.json"
    policy_file.write_text("invalid json")
    
    ctx_file = tmp_path / "context.json"
    ctx_file.write_text("{}")
    
    result = runner.invoke(main, ["--policy", str(policy_file), "--ctx", str(ctx_file)])
    
    assert result.exit_code != 0
