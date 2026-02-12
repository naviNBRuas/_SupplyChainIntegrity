from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Iterable, List

from .crypto import verify_signature
from .models import DependencyEntry, SBOM


class VerificationResult:
    def __init__(self, entry: DependencyEntry, ok: bool, reason: str | None = None):
        self.entry = entry
        self.ok = ok
        self.reason = reason

    def __repr__(self) -> str:  # pragma: no cover
        status = "ok" if self.ok else f"fail: {self.reason}"
        return f"{self.entry.name}@{self.entry.version} -> {status}"


def hash_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_entry(base_dir: Path, entry: DependencyEntry) -> VerificationResult:
    try:
        artifact_path = entry.resolve_path(base_dir)
    except ValueError as e:
        return VerificationResult(entry, ok=False, reason=str(e))

    if not artifact_path.is_file():
        return VerificationResult(entry, ok=False, reason=f"missing file: {artifact_path}")

    digest = hash_file(artifact_path)
    if digest != entry.sha256.lower():
        return VerificationResult(entry, ok=False, reason="sha256 mismatch")

    # Enforce that if either signature or public_key is provided, both must be present.
    has_sig = bool(entry.signature)
    has_key = bool(entry.public_key)

    if has_sig != has_key:
        return VerificationResult(entry, ok=False, reason="incomplete signature data (missing key or signature)")

    if has_sig and has_key:
        # We know both are truthy here because of the XOR check above and this AND check
        # But type checkers might complain if we don't assert or cast.
        # Since we checked boolness, we can proceed.
        # However, for strict typing, let's just use the attributes directly.
        # We need to make sure we pass strings to verify_signature.
        # Since has_sig is True, entry.signature is not None (if it was Optional[str]).
        
        payload = entry.sha256.lower().encode()
        # Pydantic ensures these are str if not None, but explicit check or cast helps helpers.
        sig = entry.signature
        pub = entry.public_key
        assert sig is not None and pub is not None
        
        is_valid, error_msg = verify_signature(payload, sig, pub)
        if not is_valid:
            return VerificationResult(entry, ok=False, reason=f"signature invalid: {error_msg}")

    return VerificationResult(entry, ok=True)


def verify_sbom(sbom: SBOM, base_dir: Path) -> List[VerificationResult]:
    return [verify_entry(base_dir, dep) for dep in sbom.dependencies]


def summarize(results: Iterable[VerificationResult]) -> tuple[int, int]:
    total = 0
    failures = 0
    for r in results:
        total += 1
        if not r.ok:
            failures += 1
    return total, failures
