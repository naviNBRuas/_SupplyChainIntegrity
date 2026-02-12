# Binary Transparency

Public/partner-verifiable ledger for released binaries and container images.

## Scope
- Transparency ledger entries for released artifacts (hash + metadata).
- Inclusion proofs and optional cross-logging to public logs.
- CLI to publish and verify entries.

## Integration
- Works with artifact-signing and build-attestation outputs.
- Complements transparency-log by focusing on distributed binaries/images.

## Roadmap (initial)
- Entry schema and submit/query CLI.
- Inclusion proof verification helpers.
- Export/replication to external logs.

## Status
Implemented; ledger wrapper and CLI are functional with validation and error handling.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=binary-transparency
```

## Usage

```python
import binary_transparency
```

## Configuration

Configure ledger endpoints, publishing policy, and verification settings via CLI
flags or module configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
