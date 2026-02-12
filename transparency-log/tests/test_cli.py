import json
from click.testing import CliRunner
from transparency_log.cli import cli


def test_cli_append(tmp_path):
    runner = CliRunner()
    result = runner.invoke(cli, ["append", str(tmp_path), '{"key": "value"}'])
    assert result.exit_code == 0
    assert "Appended entry index=0" in result.output
    assert "Root:" in result.output

def test_cli_proof_and_verify(tmp_path):
    runner = CliRunner()
    # Append
    runner.invoke(cli, ["append", str(tmp_path), '{"key": "value"}'])
    
    # Proof
    result_proof = runner.invoke(cli, ["proof", str(tmp_path), "0"])
    assert result_proof.exit_code == 0
    proof_json = result_proof.output.strip()
    
    # Verify
    result_verify = runner.invoke(cli, ["verify", str(tmp_path), proof_json])
    assert result_verify.exit_code == 0
    assert "Verification succeeded" in result_verify.output

def test_cli_show(tmp_path):
    runner = CliRunner()
    runner.invoke(cli, ["append", str(tmp_path), '{"a": 1}'])
    runner.invoke(cli, ["append", str(tmp_path), '{"b": 2}'])
    
    result = runner.invoke(cli, ["show", str(tmp_path)])
    assert result.exit_code == 0
    assert "Entries: 2" in result.output
    assert "Root:" in result.output

def test_cli_verify_fail(tmp_path):
    runner = CliRunner()
    runner.invoke(cli, ["append", str(tmp_path), '{"key": "value"}'])
    result_proof = runner.invoke(cli, ["proof", str(tmp_path), "0"])
    proof_json = result_proof.output.strip()
    
    # Tamper proof
    proof_obj = json.loads(proof_json)
    proof_obj["root_hash"] = "MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA=" # dummy
    tampered_proof = json.dumps(proof_obj)
    
    result_verify = runner.invoke(cli, ["verify", str(tmp_path), tampered_proof])
    assert result_verify.exit_code != 0
    assert "Verification failed" in result_verify.output
