import os
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from policy_engine.models import Decision, Policy
from runtime_enforcement.webhook import app

# We need to make sure we don't rely on global state from previous tests if possible,
# but TestClient isolates requests. Lifespan state is per TestClient context usually.

@pytest.fixture
def mock_policy_file(tmp_path):
    p = tmp_path / "policy.json"
    p.write_text("{}")
    return p

def test_health_check_no_policy():
    # Ensure env var is not set or points to nothing
    with patch.dict(os.environ, {"POLICY_PATH": "nonexistent.json"}):
        with TestClient(app) as client:
            response = client.get("/health")
            assert response.status_code == 200
            assert response.json()["status"] == "ok"
            assert response.json()["policy_loaded"] is False

def test_validate_no_policy_loaded():
    with patch.dict(os.environ, {"POLICY_PATH": "nonexistent.json"}):
        with TestClient(app) as client:
            response = client.post("/validate", json={"evidence": {}})
            assert response.status_code == 503
            assert "Policy not loaded" in response.json()["detail"]

@patch("runtime_enforcement.webhook.evaluate_admission")
@patch("runtime_enforcement.webhook.enforce")
def test_validate_allowed(mock_enforce, mock_eval, mock_policy_file):
    mock_eval.return_value = Decision(allow=True)
    mock_enforce.return_value = True
    
    with patch.dict(os.environ, {"POLICY_PATH": str(mock_policy_file)}):
        with TestClient(app) as client:
            response = client.post("/validate", json={"evidence": {"foo": "bar"}})
            assert response.status_code == 200
            assert response.json()["allowed"] is True

@patch("runtime_enforcement.webhook.evaluate_admission")
@patch("runtime_enforcement.webhook.enforce")
def test_validate_denied(mock_enforce, mock_eval, mock_policy_file):
    mock_eval.return_value = Decision(allow=False, reasons=["bad"])
    mock_enforce.side_effect = RuntimeError("Denied")
    
    with patch.dict(os.environ, {"POLICY_PATH": str(mock_policy_file)}):
        with TestClient(app) as client:
            response = client.post("/validate", json={"evidence": {}})
            assert response.status_code == 403
            assert "Denied" in response.json()["detail"]