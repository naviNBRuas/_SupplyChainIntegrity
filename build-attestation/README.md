# Build Attestation

Cryptographic provenance for every build: capture who/what/when/where/how, produce verifiable attestations, and expose verification hooks.

## Scope
- Attestation schemas and canonical serialization for build metadata.
- Primitives for signing and verifying attestations.
- Runtimes/engines that can be dropped into CI/CD pipelines.

## Integration
- Intended to be consumed standalone or alongside other modules.
- CLI & library surfaces available; pin releases via tags on this directory.
- Keep build metadata inputs minimal and deterministic to enable reproducibility.

## Install
```
pip install -e .
```

## CLI usage
- Generate keys: `build-attest keygen --private-out private.pem --public-out public.pem`
- Create attestation: `build-attest attest ./artifact.bin --builder-id ci://job/123 --build-type binary --private-key private.pem --out attestation.json`
- Verify attestation: `build-attest verify attestation.json --public-key public.pem`

## Delivered
- Attestation model + canonical serialization
- Ed25519 signing/verification
- CLI for keygen/attest/verify

## Status
Library and CLI are functional; add tests and pipeline examples as you integrate.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=build-attestation
```

## Usage

```python
import build_attestation
```

## Configuration

Configure builder identity, signing keys, and attestation metadata via CLI flags
or library configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
