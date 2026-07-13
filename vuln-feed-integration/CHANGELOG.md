# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-07-13

### Added
- Initial stable release. Vulnerability/advisory feed ingestion and matching for
  SupplyChain-Integrity.
- Test suite covering the package's core behavior.
- Declared `sbom-generator` as a real dependency (`file:../sbom-generator`) — the source
  unconditionally imports `sbom_generator.models`, but this was never declared, relying entirely
  on a test-only conftest mock-if-absent shim.

### Fixed
- Tests constructed `sbom_generator.models.Component` with only `name`/`version`, but the real
  model also requires `path` and `sha256`. This worked only by accident when `sbom-generator`
  wasn't installed, since a `conftest.py` fallback silently swapped in a lighter mock schema with
  fewer required fields — the moment the real sibling package was present (as it now always is,
  once declared as a dependency), every test failed with a pydantic validation error. Updated the
  tests to build valid `Component` instances and removed the now-dead mock shim.
