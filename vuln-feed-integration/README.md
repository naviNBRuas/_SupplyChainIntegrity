# Vulnerability & Advisory Integration

Continuously match SBOM contents and artifacts against vulnerability/advisory feeds.

## Scope
- Ingest feeds (e.g., OSV, NVD) and cache locally.
- Correlate SBOM inventory to advisories.
- CLI/reporting for drift and newly discovered issues.

## Integration
- Consumes SBOMs from sbom-generator and dependency-verifier.
- Feeds alerts to policy-engine and audit-reporting.

## Features
- **Ingest**: Fetch advisories from OSV (Open Source Vulnerability) DB.
- **Scan**: Match SBOM components against downloaded advisories using semantic versioning.

## Usage

### Ingest Advisories
```bash
vuln-scan ingest --ecosystem PyPI --package requests --out advisories.json
```

### Scan SBOM
```bash
vuln-scan scan sbom.json advisories.json
```

## Status
Functional prototype.
- Implemented `ingest` command for OSV.
- Implemented `scan` command with `packaging` based version comparison.
- Unit tests included.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=vuln-feed-integration
```

## Usage

```python
import vuln_feed_integration
```

## Configuration

Configure feeds, caching, and scan output via CLI flags or module configuration
helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
