# Provenance Aggregator

Consolidates attestations, signatures, SBOMs, and transparency proofs into a unified, queryable record per artifact or release.

## Scope
- Ingest from build-attestation, artifact-signing, dependency-verifier, transparency-log.
- Normalize and store provenance records with linkage to artifacts/versions.
- Query/report interfaces for downstream policy-engine and audit-reporting.

## Integration
- Central evidence hub powering policy decisions and audits.
- Exposes APIs/CLI for retrieval and export.

## Roadmap (initial)
- Evidence schema and storage abstraction.
- CLI to ingest and query provenance bundles.
- Exporters for audit-reporting and dashboards.

## Status
Scaffolding in place; implement evidence store and query surfaces next.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=provenance-aggregator
```

## Usage

```python
import provenance_aggregator
```

## Configuration

Configure evidence ingestion sources, storage backends, and export formats via
CLI flags or module configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
