# Dependency Verifier

Dependency trust, validation, and policy enforcement for third-party and transitive components.

## Scope
- Inventory and SBOM ingestion for dependencies.
- Trust policy evaluation (signatures, checksums, source authenticity).
- Runtime hooks to block or warn on policy violations.

## Integration
- Operates independently; can be paired with Reproducible Builds for higher assurance.
- CLI/library APIs available; versioned per-module.
- Emits human-readable verification output; machine-readable reports can be added.

## Install
```
pip install -e .
```

## CLI usage
- Verify dependencies from an SBOM: `dependency-verify verify ./sbom.json --base-dir ./artifacts`
- Output results as JSON: `dependency-verify verify ./sbom.json --json`

SBOM schema (minimal):
```json
{
	"source": "ci://job/123",
	"dependencies": [
		{
			"name": "libfoo",
			"version": "1.2.3",
			"path": "artifacts/libfoo-1.2.3.tgz",
			"sha256": "<sha256>"
		}
	]
}
```
Optional: include `signature` (base64 over sha256) and `public_key` (PEM) per entry to enforce signature verification.

## Features
- **SBOM Ingestion**: Validates SBOM structure using Pydantic models.
- **Integrity Check**: Verifies SHA256 digests of artifacts.
- **Signature Verification**: Supports Ed25519, RSA (PKCS#1 v1.5 with SHA256), and ECDSA (P-256 with SHA256).
- **Security**: Protects against directory traversal attacks in artifact paths.
- **Reporting**: Supports both human-readable text and machine-readable JSON output.

## Delivered
- SBOM ingestion (pydantic model)
- Digest + optional signature verification per dependency
- CLI for batch verification with JSON support

## Status
Functional verification pipeline; extend with richer policies and report emitters.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=dependency-verifier
```

## Usage

```python
import dependency_verifier
```

## Configuration

Configure SBOM inputs, signature enforcement, and report output via CLI flags
or library configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
