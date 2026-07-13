from pathlib import Path
import json
import pytest
from vuln_feed_integration.scanner import load_advisories, scan_sbom
from vuln_feed_integration.models import Advisory

# We need to import the mocked SBOM from somewhere or define it again if the mock in conftest isn't automatically picked up for type hints,
# but for runtime, conftest should have patched sys.modules.
# However, to instantiate the objects, we need access to the class.
# Since we patched sys.modules["sbom_generator.models"], we can import it.
from sbom_generator.models import SBOM, Component

def test_load_advisories(tmp_path):
    adv_data = {
        "advisories": [
            {
                "id": "CVE-2023-1234",
                "package": "requests",
                "affected_versions": ["2.28.0"],
                "severity": "high",
                "summary": "Bad things"
            }
        ]
    }
    f = tmp_path / "advisories.json"
    f.write_text(json.dumps(adv_data))
    
    advisories = load_advisories(f)
    assert len(advisories) == 1
    assert advisories[0].id == "CVE-2023-1234"
    assert advisories[0].package == "requests"

def test_scan_sbom_exact_match():
    # Setup Advisory
    adv = Advisory(
        id="CVE-2023-1234",
        package="requests",
        affected_versions=["2.28.0"],
        severity="high"
    )
    
    # Setup SBOM
    sbom = SBOM(components=[
        Component(name="requests", version="2.28.0", path="/app/requests", sha256="0" * 64),
        Component(name="flask", version="1.0.0", path="/app/flask", sha256="0" * 64)
    ])
    
    results = scan_sbom(sbom, [adv])
    
    assert len(results) == 1
    assert results[0].component == "requests"
    assert results[0].version == "2.28.0"
    assert results[0].advisory_id == "CVE-2023-1234"

def test_scan_sbom_no_match():
    adv = Advisory(
        id="CVE-2023-1234",
        package="requests",
        affected_versions=["2.28.0"],
        severity="high"
    )
    
    # Version mismatch
    sbom = SBOM(components=[
        Component(name="requests", version="2.29.0", path="/app/requests", sha256="0" * 64)
    ])
    
    results = scan_sbom(sbom, [adv])
    assert len(results) == 0

def test_scan_sbom_wildcard():
    adv = Advisory(
        id="CVE-2023-9999",
        package="log4j",
        affected_versions=["*"],
        severity="critical"
    )
    
    sbom = SBOM(components=[
        Component(name="log4j", version="2.0.0", path="/app/log4j", sha256="0" * 64)
    ])
    
    results = scan_sbom(sbom, [adv])
    assert len(results) == 1

def test_scan_sbom_invalid_version():
    adv = Advisory(
        id="CVE-XXX",
        package="weird-lib",
        affected_versions=["1.0.0"]
    )
    
    # Component has invalid version
    sbom = SBOM(components=[
        Component(name="weird-lib", version="not-a-version", path="/app/weird-lib", sha256="0" * 64)
    ])
    
    # Should log warning but not crash
    results = scan_sbom(sbom, [adv])
    assert len(results) == 0
