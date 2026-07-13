# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-07-13

### Added
- Initial stable release. Hardened, non-root Docker build-runner images (Go, Node, Python) with a
  pinned toolchain and a pre-build-hook entrypoint.
- Verified `make build test` (docker build + smoke test) passes for all three images.
