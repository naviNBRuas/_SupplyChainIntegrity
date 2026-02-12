from __future__ import annotations

import abc
import json
import logging
from pathlib import Path
from typing import List, Optional

import requests
from pydantic import BaseModel

from .models import Advisory

logger = logging.getLogger(__name__)

class FeedClient(abc.ABC):
    """Abstract base class for vulnerability feed clients."""

    @abc.abstractmethod
    def fetch(self) -> List[Advisory]:
        """Fetch advisories from the remote feed."""
        pass

    def save(self, advisories: List[Advisory], output_path: Path) -> None:
        """Save fetched advisories to a local file."""
        data = [a.dict() for a in advisories]
        output_path.write_text(json.dumps(data, indent=2))
        logger.info(f"Saved {len(advisories)} advisories to {output_path}")

class OSVClient(FeedClient):
    """Client for fetching advisories from OSV (Open Source Vulnerability) DB.
    
    Note: This is a simplified implementation targeting a specific ecosystem or query
    for demonstration purposes, as OSV is a query-based API or large zip dump.
    Here we simulate fetching by querying for a known package or fetching a small list.
    For a full production integration, this would likely download the OSV dump for an ecosystem (e.g., PyPI).
    """

    def __init__(self, ecosystem: str = "PyPI", package_name: Optional[str] = None):
        self.ecosystem = ecosystem
        self.package_name = package_name
        self.api_url = "https://api.osv.dev/v1/query"

    def fetch(self) -> List[Advisory]:
        """
        Fetches advisories. If package_name is provided, queries specifically for it.
        Otherwise, this is a placeholder for a bulk download strategy.
        """
        if self.package_name:
            return self._query_package(self.package_name)
        
        # In a real scenario, bulk download logic would go here.
        # For now, we return an empty list or raise NotImplementedError to encourage specific usage
        logger.warning("Bulk fetch not fully implemented in this prototype. defaulting to empty.")
        return []

    def _query_package(self, package: str) -> List[Advisory]:
        payload = {
            "package": {
                "name": package,
                "ecosystem": self.ecosystem
            }
        }
        try:
            resp = requests.post(self.api_url, json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            vulns = data.get("vulns", [])
            return self._parse_osv_vulns(vulns)
        except requests.RequestException as e:
            logger.error(f"Failed to fetch OSV data for {package}: {e}")
            return []

    def _parse_osv_vulns(self, vulns: list) -> List[Advisory]:
        advisories = []
        for v in vulns:
            # Extract basic info
            adv_id = v.get("id")
            summary = v.get("summary") or v.get("details", "")[:100]
            
            # Extract affected versions
            affected_versions = []
            for affected in v.get("affected", []):
                # OSV uses ranges, but we'll try to extract specific versions if listed,
                # or just keep the range string if we were supporting complex matching.
                # For this simple prototype, we just grab 'versions' if available.
                if "versions" in affected:
                    affected_versions.extend(affected["versions"])
            
            # Simple mapping to our Advisory model
            # Note: The 'package' field in Advisory implies the package name.
            # OSV JSON has it nested.
            pkg_name = self.package_name or "unknown" # simplified
            
            advisories.append(Advisory(
                id=adv_id,
                package=pkg_name,
                affected_versions=affected_versions,
                severity="medium", # OSV severity is complex (CVSS), hardcoding for prototype
                summary=summary
            ))
        return advisories
