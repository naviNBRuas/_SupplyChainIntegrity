# Umbrella CLI

Unified command surface that routes to all modules for a cohesive developer/operator experience.

## Scope
- Single entrypoint that shells out to module CLIs or invokes shared libraries.
- Shared config handling (key paths, log endpoints, policy bundles).
- Plugin mechanism to add/enable module commands.

## Integration
- Wraps build-attestation, artifact-signing, dependency-verifier, reproducible-builds, tamper-detection, and new modules.

## Roadmap (initial)
- CLI skeleton with command grouping per module.
- Shared configuration loader.
- Thin wrappers that delegate to module CLIs.

## Status
Stable core. CLI skeleton and shared configuration loader are implemented.
Ready for module integration.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=cli-unifier
```

## Usage

```python
import cli_unifier
```

## Configuration

Configure module routing, shared config paths, and plugin discovery via the CLI
configuration file and environment variables.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
