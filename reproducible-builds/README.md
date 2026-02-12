# Reproducible Builds

Deterministic build pipelines to ensure byte-for-byte reproducibility across environments.

## Scope
- Guidance and tooling to eliminate nondeterminism in build steps.
- Runtimes/engines for pinned toolchains, hermetic inputs, and controlled environments.
- Verification routines to compare outputs across builds.

## Integration
- Works alone or with Build Attestation and Artifact Signing to form a full provenance chain.
- CLI + library helpers; versioned per-module.
- Designed to be CI/CD friendly with minimal prerequisites.

## Install
```
pip install -e .
```

## CLI usage
- Snapshot a build output directory: `repro-builds snapshot ./dist --out build-a.json`
- Compare two snapshots: `repro-builds compare build-a.json build-b.json`

## Delivered
- Deterministic snapshotting (hash-based) with ignore set
- Snapshot diffing for added/removed/changed files
- CLI for snapshot/compare

## Status
Functional snapshot/diff pipeline; extend with toolchain pinning helpers and CI templates.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=reproducible-builds
```

## Usage

```python
import reproducible_builds
```

## Configuration

Configure snapshot ignore sets, output paths, and comparison modes via CLI flags
or module configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
