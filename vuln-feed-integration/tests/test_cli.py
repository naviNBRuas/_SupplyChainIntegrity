from pathlib import Path
from click.testing import CliRunner
from unittest.mock import MagicMock, patch
import pytest
from vuln_feed_integration.cli import main
from sbom_generator.models import SBOM, Component
import json

@pytest.fixture
def runner():
    return CliRunner()

def test_ingest_command(runner, tmp_path):
    output_file = tmp_path / "advisories.json"
    
    with patch("vuln_feed_integration.ingest.requests.post") as mock_post:
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "vulns": [
                {
                    "id": "OSV-2023-1",
                    "summary": "Test Vuln",
                    "affected": [{"versions": ["1.0.0"]}]
                }
            ]
        }
        mock_post.return_value = mock_resp
        
        result = runner.invoke(main, ["ingest", "--package", "test-pkg", "--out", str(output_file)])
        assert result.exit_code == 0
        assert output_file.exists()
        
        data = json.loads(output_file.read_text())
        assert len(data) == 1
        assert data[0]["id"] == "OSV-2023-1"

def test_scan_command(runner, tmp_path):
    # Create dummy files
    sbom_file = tmp_path / "sbom.json"
    adv_file = tmp_path / "adv.json"
    
    # We need to ensure the mocked SBOM works here. 
    # Since we are invoking via CLI, we are relying on the global patch in conftest.py
    
    # Create valid JSON for our MockSBOM
    sbom_data = {
        "components": [
            {"name": "test-pkg", "version": "1.0.0", "path": "/app/test-pkg", "sha256": "0" * 64}
        ]
    }
    sbom_file.write_text(json.dumps(sbom_data))
    
    adv_data = {
        "advisories": [
            {
                "id": "TEST-1", 
                "package": "test-pkg", 
                "affected_versions": ["1.0.0"]
            }
        ]
    }
    adv_file.write_text(json.dumps(adv_data))
    
    result = runner.invoke(main, ["scan", str(sbom_file), str(adv_file)])
    assert result.exit_code == 0
    assert "TEST-1" in result.output
