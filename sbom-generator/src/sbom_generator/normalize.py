"""
SBOM Normalization Module.

This module provides functionality to normalize external SBOM formats (SPDX, CycloneDX)
into the internal SBOM model.
"""
from __future__ import annotations

import json
import logging
from typing import Any

from .models import Component, SBOM

logger = logging.getLogger(__name__)


def normalize(raw: str) -> SBOM:
    """Normalize SPDX or CycloneDX minimal JSON into internal SBOM. Supports minimal fields."""
    try:
        data: Any = json.loads(raw)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse SBOM JSON: {e}")
        raise ValueError(f"Invalid JSON content: {e}") from e

    if isinstance(data, dict) and data.get("bomFormat") == "CycloneDX":
        components = []
        for comp in data.get("components", []):
            name = comp.get("name", "unknown")
            version = comp.get("version", "")
            hashes = comp.get("hashes", [])
            sha = ""
            for h in hashes:
                if h.get("alg", "").lower() == "sha-256":
                    sha = h.get("content", "")
            components.append(Component(name=name, version=version, path=name, sha256=sha))
        return SBOM(format="cyclonedx", components=components, source=data.get("metadata", {}).get("component", {}).get("name"))

    if isinstance(data, dict) and data.get("spdxVersion"):
        components = []
        for pkg in data.get("packages", []):
            name = pkg.get("name", "unknown")
            version = pkg.get("versionInfo", "")
            sha = ""
            for chk in pkg.get("checksums", []):
                if chk.get("algorithm", "").lower() == "sha256":
                    sha = chk.get("checksumValue", "")
            components.append(Component(name=name, version=version, path=name, sha256=sha))
        return SBOM(format="spdx", components=components, source=data.get("name"))

    # Fallback: assume already our format
    return SBOM.from_json(raw)
