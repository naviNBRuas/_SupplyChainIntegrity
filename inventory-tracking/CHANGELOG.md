# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-07-13

### Added
- Initial stable release. Inventory and asset tracking API for SupplyChain-Integrity.
- `pyproject.toml` packaging metadata (was `requirements.txt`-only, not pip-installable as a package).
- Test suite covering the package's core behavior.

### Fixed
- `StockMovement.product_id`/`from_location_id`/`to_location_id` never declared `foreign_key=`,
  so SQLAlchemy couldn't resolve the model's relationships (`NoForeignKeysError`) under recent
  SQLAlchemy versions. Declared the missing foreign keys.
- Relaxed exact dependency pins (`==`) to minimum-version bounds (`>=`); the exact pins pulled a
  `pydantic-core` version with no prebuilt wheel for current Python, forcing a from-source Rust
  build that fails without a Rust toolchain.
