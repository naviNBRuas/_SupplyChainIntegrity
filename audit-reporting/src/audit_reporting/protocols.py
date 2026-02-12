from __future__ import annotations
from typing import Protocol, List, Optional, Any, Iterable

class EvidenceBundle(Protocol):
    artifact_digest: str
    signature_envelope: Optional[Any]
    attestation: Optional[Any]
    sbom: Optional[Any]
    transparency_proof: Optional[Any]
    vulnerabilities: Optional[List[Any]]

class EvidenceStore(Protocol):
    def list(self) -> Iterable[str]:
        ...
    
    def get(self, artifact_id: str) -> Optional[EvidenceBundle]:
        ...
