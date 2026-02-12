# Tamper Detection

Post-build integrity monitoring to detect drift or tampering after distribution.

## Scope
- Reference measurements and expected-state manifests for artifacts.
- Monitoring engines to watch registries, storage buckets, and delivery edges.
- Alerting and remediation hooks when drift is detected.

## Integration
- Complements Artifact Signing and Build Attestation for continuous assurance.
- CLI/library APIs; versioned per-module.
- Designed for pluggable storage backends and observable outputs.

## Install
```
pip install -e .
```

## CLI usage
- Record manifest: `tamper-check record ./artifact-dir --out manifest.json`
- Check current state vs manifest: `tamper-check check ./artifact-dir manifest.json`

## Delivered
- Manifest generation (hash-based) with ignores
- Drift detection (added/removed/changed files)
- CLI for record/check

## Status
Functional manifest + drift detection; extend with watchers and alerting webhooks as needed.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=tamper-detection
```

## Usage

```python
import tamper_detection
```

## Configuration

Configure ignore patterns, storage backends, and alerting hooks via CLI flags
or module configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
