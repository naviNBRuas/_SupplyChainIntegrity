# Secure Build Runners

Golden, hermetic runner images and configs to support reproducible, trustworthy builds.

## Scope
- Pinned toolchains and hermetic environment definitions.
- Runner hardening guidance (isolation, minimal base, non-root, network controls).
- Hooks to emit build-attestation artifacts automatically.

## Integration
- Feeds reproducible-builds and build-attestation modules.
- Starter images/configs for CI systems.

## Roadmap (initial)
- [x] Reference runner definitions (Dockerfiles, scripts) with pinned versions.
- [x] Standardized entrypoint with pre/post build hooks.
- [ ] Guidance for GitHub Actions/GitLab/Argo/Tekton integration.
- [ ] Optional attestation emission step templates.

## Status
Base runner images (Go, Node, Python) implemented with pinned toolchains, non-root users, and hook support.
Ready for integration testing.

## Standalone Installation

```bash
git clone https://github.com/navinBRuas/_SupplyChainIntegrity.git
```

Use `secure-build-runners/` to build runner images with the provided Dockerfiles.

## Usage

Build and publish runner images, then reference them in CI workflows.

## Configuration

Configure toolchain versions and build hooks in the runner Dockerfiles and
entrypoint scripts.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
