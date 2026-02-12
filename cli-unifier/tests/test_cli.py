import sys
from unittest.mock import patch, MagicMock
from click.testing import CliRunner
from cli_unifier.cli import main

def test_list_commands():
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "build-attestation" in result.output
    assert "artifact-signing" in result.output

@patch("subprocess.run")
def test_proxy_command_execution(mock_run):
    mock_run.return_value = MagicMock(returncode=0)
    runner = CliRunner()
    
    # Simulate: sci build-attestation --flag value
    result = runner.invoke(main, ["build-attestation", "--flag", "value"])
    
    assert result.exit_code == 0
    mock_run.assert_called_once()
    
    args = mock_run.call_args[0][0]
    # Expect: [python, -m, build_attestation.cli, --flag, value]
    assert args[0] == sys.executable
    assert args[2] == "build_attestation.cli"
    assert "--flag" in args
    assert "value" in args

@patch("subprocess.run")
def test_proxy_command_failure(mock_run):
    # Simulate a non-zero exit code from the subprocess
    mock_run.return_value = MagicMock(returncode=123)
    runner = CliRunner()
    
    result = runner.invoke(main, ["build-attestation"])
    
    # Click captures the sys.exit(123) as exit_code 123
    assert result.exit_code == 123

@patch("subprocess.run")
def test_proxy_command_not_found(mock_run):
    mock_run.side_effect = FileNotFoundError
    runner = CliRunner()
    
    result = runner.invoke(main, ["build-attestation"])
    
    assert result.exit_code == 1
    assert "Error: Module executable not found" in result.output
