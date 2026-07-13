# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-07-13

### Added
- Initial stable release. Runtime admission controls for SupplyChain-Integrity.
- Test suite covering the package's core behavior.

### Fixed
- The local dependency on `policy-engine` was declared as `file://../policy-engine`, which urllib
  parses as a remote URI (`..` becomes the netloc), breaking every install. Fixed to
  `file:../policy-engine`.
