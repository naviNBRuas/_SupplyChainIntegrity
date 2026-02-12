# Artifact Signing

Integrity and authenticity guarantees for built artifacts through signing and verification workflows.

## Scope
- Key management abstractions for signing keys (HSM/KMS-friendly interfaces planned).
- Signing primitives and engines for binaries, containers, and packages.
- Verification flows with policy-driven trust decisions.

## Integration
- Can be used alone or with Build Attestation and Tamper Detection.
- CLI and library entrypoints; versioned independently via tags.
- Designed for offline and online verification modes.

## Install
```
pip install -e .
```

## CLI usage
- Keygen: `artifact-sign keygen --private-out private.pem --public-out public.pem`
- Sign: `artifact-sign sign ./artifact.bin --private-key private.pem --out artifact.sig`
- Verify: `artifact-sign verify ./artifact.bin artifact.sig --public-key public.pem`

## Delivered
- Ed25519 keygen, signing, and verification
- Detached signature envelope with digest binding
- CLI for key lifecycle and verification

## Status
Library and CLI are functional; extend with HSM/KMS adapters and policy hooks as needed.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=artifact-signing
```

## Usage

```python
import artifact_signing
```

## Configuration

Configure key paths, signing algorithms, and verification policies via CLI flags
or library configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
