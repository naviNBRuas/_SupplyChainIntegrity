import json
import pytest
from provenance_aggregator.models import EvidenceBundle

def test_evidence_bundle_serialization():
    data = {
        "artifact_id": "pkg:pypi/django@1.11.1",
        "artifact_digest": "sha256:12345",
        "signature_envelope": {"sig": "xyz"},
        "attestation": {"type": "provenance"},
        "sbom": {"components": []},
        "transparency_proof": {"log_index": 10},
        "vulnerabilities": [{"cve": "CVE-2023-1234"}]
    }
    bundle = EvidenceBundle(**data)
    json_str = bundle.to_json()
    loaded = EvidenceBundle.from_json(json_str)
    
    assert loaded.artifact_id == data["artifact_id"]
    assert loaded.artifact_digest == data["artifact_digest"]
    assert loaded.vulnerabilities == data["vulnerabilities"]

def test_evidence_bundle_minimal():
    bundle = EvidenceBundle(artifact_id="simple")
    assert bundle.artifact_id == "simple"
    assert bundle.artifact_digest is None
