# Secrets & Config Hygiene

Pre-publish and pre-commit scanning for embedded secrets, config drift, and metadata linting.

## Features

- **Secret Scanning**: Detects AWS keys, generic tokens, and private keys.
- **Config Hygiene**:
    - Checks `requirements.txt` for unpinned dependencies.
    - Checks `pyproject.toml` for missing metadata (e.g., `description`).
- **Extensible**: Plugin-based architecture for adding new detectors.
- **Fast**: optimized for speed with efficient file walking and ignore logic.

## Installation

```bash
pip install .
```

## Usage

### CLI

Scan the current directory:
```bash
secrets-scan .
```

Scan specific directory and ignore some files:
```bash
secrets-scan /path/to/project --allowlist .gitignore
```

Output JSON format:
```bash
secrets-scan . --json
```

Verbose mode:
```bash
secrets-scan . --verbose
```

### Library

```python
from pathlib import Path
from secrets_config_hygiene.scanner import Scanner

scanner = Scanner()
findings = scanner.scan(Path("."))
for finding in findings:
    print(f"{finding.path}:{finding.line_number} - {finding.kind}")
```

## Configuration

### Ignoring Files

The scanner respects common ignore patterns by default (`.git`, `__pycache__`, `node_modules`, `venv`, etc.).
You can provide an additional allowlist file (compatible with `.gitignore` syntax) via `--allowlist`.

## Development

### Architecture

The core logic is in `src/secrets_config_hygiene/scanner.py`. It uses a list of `Detector` classes found in `src/secrets_config_hygiene/detectors/`.

To add a new detector:
1. Inherit from `BaseDetector` in `src/secrets_config_hygiene/detectors/base.py`.
2. Implement the `check(self, file_path: Path, content: str) -> List[Finding]` method.
3. Register your detector in `scanner.py` (or dynamically in the future).

### Testing

Run tests with:
```bash
python3 -m unittest discover tests
```

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=secrets-config-hygiene
```

## Usage

```python
import secrets_config_hygiene
```

## Configuration

Configure allowlists, detectors, and output formats via CLI flags and scanner
configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.