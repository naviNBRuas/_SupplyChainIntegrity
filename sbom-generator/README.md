# SBOM Generator & Normalizer

Produce and normalize SBOMs (SPDX/CycloneDX) to feed dependency-verifier and policy-engine.

## Scope
- SBOM generation hooks for common ecosystems.
- Normalization to a consistent internal model.
- CLI to emit SBOMs and validate schema.

## Integration
- Feeds dependency-verifier and policy-engine.
- Can attach SBOM references to build-attestation outputs.

## Install
```bash
pip install -e .
```

## CLI usage
- Generate from directory: `sbom-gen generate ./dist --out sbom.json --source myproject`
- Normalize external SBOM: `sbom-gen normalize-cmd cyclonedx.json --out normalized.json`

## Library usage
```python
from sbom_generator import generate_directory_sbom, normalize

sbom = generate_directory_sbom(Path("./dist"), source="myproject")
print(sbom.to_json())

# Normalize SPDX/CycloneDX
normalized = normalize(cyclonedx_json)
```

## Status
Functional generation and normalization for directories; extend with package manager hooks (pip, npm, cargo) as needed.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=sbom-generator
```

## Usage

```python
import sbom_generator
```

## Configuration

Configure SBOM formats, output paths, and normalization rules via CLI flags or
module configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
