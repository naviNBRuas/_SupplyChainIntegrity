from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Iterable, List

from packaging.version import parse as parse_version, InvalidVersion

from .models import Advisory, MatchResult
from sbom_generator.models import SBOM

logger = logging.getLogger(__name__)

def load_advisories(path: Path) -> List[Advisory]:
    """
    Load advisories from a JSON file.
    
    Args:
        path: Path to the JSON file containing advisories.
        
    Returns:
        A list of Advisory objects.
    """
    try:
        content = path.read_text()
        raw = json.loads(content)
        if isinstance(raw, dict):
            raw = raw.get("advisories", [])
        return [Advisory.parse_obj(a) for a in raw]
    except (json.JSONDecodeError, OSError) as e:
        logger.error(f"Failed to load advisories from {path}: {e}")
        return []


def scan_sbom(sbom: SBOM, advisories: Iterable[Advisory]) -> List[MatchResult]:
    """
    Scan an SBOM against a list of advisories to find vulnerabilities.
    
    Args:
        sbom: The SBOM object to scan.
        advisories: An iterable of Advisory objects.
        
    Returns:
        A list of MatchResult objects indicating vulnerabilities found.
    """
    results: List[MatchResult] = []
    adv_map = {}
    for adv in advisories:
        adv_map.setdefault(adv.package, []).append(adv)

    for comp in sbom.components:
        potential_matches = adv_map.get(comp.name, [])
        if not potential_matches:
            continue
            
        try:
            comp_version = parse_version(comp.version)
        except InvalidVersion:
            logger.warning(f"Invalid version for component {comp.name}: {comp.version}")
            continue

        for adv in potential_matches:
            is_vulnerable = False
            
            # Check if explicit version list matches
            if adv.affected_versions:
                if "*" in adv.affected_versions:
                    is_vulnerable = True
                else:
                    for aff_ver_str in adv.affected_versions:
                        try:
                            if parse_version(aff_ver_str) == comp_version:
                                is_vulnerable = True
                                break
                        except InvalidVersion:
                            continue
            
            # If we had range support (e.g. >=1.0, <2.0), we would check it here.
            # Current Advisory model only supports list of affected versions.

            if is_vulnerable:
                results.append(
                    MatchResult(
                        component=comp.name,
                        version=comp.version,
                        advisory_id=adv.id,
                        severity=adv.severity,
                        summary=adv.summary,
                    )
                )
    return results
