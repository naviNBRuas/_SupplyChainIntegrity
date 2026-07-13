# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2026-07-13

### Fixed
- CI/release install only requested the (nonexistent) `[dev]` extra, so `pytest-cov` was never
  installed even though `pytest.ini` requires it via `--cov` addopts, breaking every CI/release run.
  Install `pytest-cov` unconditionally.

## [1.0.0] - 2026-07-13

### Added
- Initial stable release. Append-only Merkle-based transparency log for SupplyChain-Integrity.
- Test suite covering the package's core behavior.
