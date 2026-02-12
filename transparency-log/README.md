# Transparency Log

Append-only, verifiable log for attestations, signatures, and events (Rekor-style) to enable public/partner verifiability and auditability.

## Scope
- Append-only log with Merkle-tree backed inclusion proofs.
- Submission/verification APIs and CLI.
- Pluggable storage (local FS, object storage) and optional witness/co-signer.

## Integration
- Accepts entries from build-attestation, artifact-signing, dependency-verifier, and tamper-detection.
- Emits inclusion proofs for downstream verifiers/admission controllers.
- Designed to interop with Sigstore/Rekor concepts.

## Install
```bash
pip install -e .
```

## CLI usage
- Append an entry: `transparency-log append /tmp/log '{"key":"value"}'`
- Get inclusion proof: `transparency-log proof /tmp/log 0`
- Verify proof: `transparency-log verify /tmp/log '<proof-json>'`
- Show log state: `transparency-log show /tmp/log`

## Library usage
```python
from transparency_log import TransparencyLog

log = TransparencyLog(Path("/tmp/log"))
entry = log.append({"artifact": "sha256:abc123"})
proof = log.get_proof(entry.index)
assert log.verify(proof)
```

## Status
Functional Merkle tree log with inclusion proofs; extend with checkpointing, replication, and witness cosigning.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=transparency-log
```

## Usage

```python
import transparency_log
```

## Configuration

Configure storage roots, checkpointing, and witness settings via CLI flags or
module configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
