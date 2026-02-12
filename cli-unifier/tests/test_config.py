import json
from pathlib import Path
from cli_unifier.config import load_config, Config

def test_config_defaults():
    c = Config()
    assert c.log_endpoint is None
    assert c.key_path is None

def test_config_loading(tmp_path):
    config_file = tmp_path / "config.json"
    data = {
        "log_endpoint": "https://logs.example.com",
        "key_path": "/tmp/keys",
        "policy_bundle": "policy.rego"
    }
    config_file.write_text(json.dumps(data), encoding="utf-8")
    
    c = load_config(config_file)
    assert c.log_endpoint == "https://logs.example.com"
    assert c.key_path == "/tmp/keys"
    assert c.policy_bundle == "policy.rego"
    assert c.get("unknown") is None

def test_config_missing_file(tmp_path):
    c = load_config(tmp_path / "nonexistent.json")
    assert c.log_endpoint is None
