import pytest
from click.testing import CliRunner
from provenance_aggregator.cli import cli
from provenance_aggregator.models import EvidenceBundle

@pytest.fixture
def runner():
    return CliRunner()

@pytest.fixture
def bundle_file(tmp_path):
    b = EvidenceBundle(artifact_id="cli-test")
    p = tmp_path / "bundle.json"
    p.write_text(b.to_json())
    return p

def test_put_command(runner, tmp_path, bundle_file):
    root = tmp_path / "root"
    result = runner.invoke(cli, ["put", str(root), "cli-test", "--bundle", str(bundle_file)])
    assert result.exit_code == 0
    assert "Stored evidence" in result.output

def test_put_mismatch(runner, tmp_path, bundle_file):
    root = tmp_path / "root"
    # Mismatch artifact_id
    result = runner.invoke(cli, ["put", str(root), "wrong-id", "--bundle", str(bundle_file)])
    assert result.exit_code != 0
    assert "mismatch" in result.output

def test_get_command(runner, tmp_path, bundle_file):
    root = tmp_path / "root"
    runner.invoke(cli, ["put", str(root), "cli-test", "--bundle", str(bundle_file)])
    
    result = runner.invoke(cli, ["get", str(root), "cli-test"])
    assert result.exit_code == 0
    assert "cli-test" in result.output

def test_get_not_found(runner, tmp_path):
    root = tmp_path / "root"
    result = runner.invoke(cli, ["get", str(root), "missing"])
    assert result.exit_code != 0
    assert "not found" in result.output

def test_ls_command(runner, tmp_path, bundle_file):
    root = tmp_path / "root"
    runner.invoke(cli, ["put", str(root), "cli-test", "--bundle", str(bundle_file)])
    
    result = runner.invoke(cli, ["ls", str(root)])
    assert result.exit_code == 0
    assert "cli-test" in result.output

def test_delete_command(runner, tmp_path, bundle_file):
    root = tmp_path / "root"
    runner.invoke(cli, ["put", str(root), "cli-test", "--bundle", str(bundle_file)])
    
    result = runner.invoke(cli, ["delete", str(root), "cli-test"])
    assert result.exit_code == 0
    assert "Deleted cli-test" in result.output
    
    # Verify it's gone
    result_get = runner.invoke(cli, ["get", str(root), "cli-test"])
    assert result_get.exit_code != 0

def test_export_command(runner, tmp_path):
    root = tmp_path / "root"
    b1 = EvidenceBundle(artifact_id="a")
    b2 = EvidenceBundle(artifact_id="b")
    
    # Manually seed store or use put command
    p1 = tmp_path / "b1.json"
    p1.write_text(b1.to_json())
    runner.invoke(cli, ["put", str(root), "a", "--bundle", str(p1)])
    
    p2 = tmp_path / "b2.json"
    p2.write_text(b2.to_json())
    runner.invoke(cli, ["put", str(root), "b", "--bundle", str(p2)])
    
    # Test export to stdout
    result = runner.invoke(cli, ["export", str(root)])
    assert result.exit_code == 0
    assert '"artifact_id":"a"' in result.output
    assert '"artifact_id":"b"' in result.output
    
    # Test export to file
    out_file = tmp_path / "out.jsonl"
    result_file = runner.invoke(cli, ["export", str(root), "--output", str(out_file)])
    assert result_file.exit_code == 0
    
    content = out_file.read_text()
    assert '"artifact_id":"a"' in content
    assert '"artifact_id":"b"' in content