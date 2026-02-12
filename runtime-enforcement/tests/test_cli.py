import json
import pytest
from click.testing import CliRunner
from unittest.mock import patch, MagicMock
from runtime_enforcement.cli import main
from runtime_enforcement.admission import EnforcementMode
from policy_engine.models import Decision

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def policy_file(tmp_path):
    p = tmp_path / "policy.json"
    p.write_text("{}")
    return p

@pytest.fixture
def evidence_file(tmp_path):
    p = tmp_path / "evidence.json"
    p.write_text('{"foo": "bar"}')
    return p

def test_cli_success(runner, policy_file, evidence_file):
    with patch("runtime_enforcement.cli.evaluate_admission") as mock_eval, \
         patch("runtime_enforcement.cli.enforce") as mock_enforce:
        
        mock_eval.return_value = Decision(allow=True)
        mock_enforce.return_value = True
        
        result = runner.invoke(main, [
            "--policy", str(policy_file),
            "--evidence", str(evidence_file),
            "--mode", "block"
        ])
        
        assert result.exit_code == 0
        assert '"allow": true' in result.output
        mock_enforce.assert_called_with(mock_eval.return_value, EnforcementMode.BLOCK)

def test_cli_deny_block(runner, policy_file, evidence_file):
    with patch("runtime_enforcement.cli.evaluate_admission") as mock_eval:
        
        mock_eval.return_value = Decision(allow=False, reasons=["fail"])
        # enforce is real, so it checks decision.allow (which is False) and raises RuntimeError
        # BUT enforce logic: if mode=BLOCK and not allowed -> raises RuntimeError
        # cli catches RuntimeError and exits 1
        
        # We need to ensure we are not mocking enforce if we want to test the try/except logic,
        # OR we mock enforce to raise RuntimeError
        
        with patch("runtime_enforcement.cli.enforce", side_effect=RuntimeError("Denied")):
            result = runner.invoke(main, [
                "--policy", str(policy_file),
                "--evidence", str(evidence_file)
            ])
            
            assert result.exit_code == 1

def test_cli_file_error(runner):
    result = runner.invoke(main, [
        "--policy", "nonexistent.json",
        "--evidence", "evidence.json"
    ])
    assert result.exit_code != 0
    # Click handles file existence due to type=click.Path(exists=True)
    # So it should be a usage error (2)
    assert result.exit_code == 2
