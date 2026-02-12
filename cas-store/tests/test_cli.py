import json
from pathlib import Path
from click.testing import CliRunner
from cas_store.cli import cli

def test_cli_put_get(tmp_path: Path):
    runner = CliRunner()
    root = tmp_path / "cas"
    src = tmp_path / "input.txt"
    src.write_text("cli test")
    
    # PUT
    result = runner.invoke(cli, ["put", str(root), str(src)])
    assert result.exit_code == 0
    digest = result.output.strip()
    assert len(digest) == 64
    
    # GET
    dest = tmp_path / "output.txt"
    result = runner.invoke(cli, ["get", str(root), digest, str(dest)])
    assert result.exit_code == 0
    assert dest.read_text() == "cli test"

def test_cli_metadata(tmp_path: Path):
    runner = CliRunner()
    root = tmp_path / "cas"
    src = tmp_path / "meta.txt"
    src.write_text("meta test")
    
    meta = {"key": "value"}
    meta_str = json.dumps(meta)
    
    # PUT with metadata
    result = runner.invoke(cli, ["put", str(root), str(src), "--metadata", meta_str])
    assert result.exit_code == 0
    digest = result.output.strip()
    
    # META
    result = runner.invoke(cli, ["meta", str(root), digest])
    assert result.exit_code == 0
    assert json.loads(result.output) == meta

def test_cli_ls(tmp_path: Path):
    runner = CliRunner()
    root = tmp_path / "cas"
    src = tmp_path / "ls.txt"
    src.write_text("ls test")
    
    runner.invoke(cli, ["put", str(root), str(src)])
    
    result = runner.invoke(cli, ["ls", str(root)])
    assert result.exit_code == 0
    assert len(result.output.strip()) == 64
