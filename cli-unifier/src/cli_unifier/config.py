from __future__ import annotations

import os
import json
from pathlib import Path
from typing import Any, Dict

CONFIG_DIR = Path.home() / ".sci"
CONFIG_FILE = CONFIG_DIR / "config.json"


class Config:
    def __init__(self, data: Dict[str, Any] | None = None) -> None:
        self._data = data or {}

    @property
    def log_endpoint(self) -> str | None:
        return self._data.get("log_endpoint")

    @property
    def key_path(self) -> str | None:
        return self._data.get("key_path")

    @property
    def policy_bundle(self) -> str | None:
        return self._data.get("policy_bundle")

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)


def load_config(path: Path | None = None) -> Config:
    """Loads configuration from the given path or default location."""
    if path is None:
        path = CONFIG_FILE
    
    if not path.exists():
        return Config()

    try:
        with open(path, "r", encoding="utf-8") as f:
            return Config(json.load(f))
    except (json.JSONDecodeError, OSError) as e:
        # In a real app, we might log a warning here
        return Config()
