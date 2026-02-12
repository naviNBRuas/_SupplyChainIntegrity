# Audit & Reporting

Compliance-grade reporting built from provenance, attestations, signatures, SBOMs, and transparency logs.

## Scope
- Generate human-readable (HTML) and machine-readable (JSON) reports.
- Evidence bundling from provenance-aggregator and policy-engine results.
- CLI to produce reports per release or artifact set.

## Integration
- Consumes data from `provenance-aggregator`.
- Outputs suitable for auditors and governance processes.

## Features
- **Formats**: JSON (machine processing), HTML (human review).
- **Data**: Checks for Signatures, Attestations, SBOMs, Transparency Logs, and Vulnerabilities.

## Usage

### CLI
The `audit-report` command generates reports from an evidence store.

```bash
# Generate JSON report to stdout
audit-report /path/to/evidence/store

# Generate HTML report to a file
audit-report /path/to/evidence/store --format html --out report.html

# Generate JSON report to a file
audit-report /path/to/evidence/store --out report.json
```

### Development

#### Dependencies
This project depends on `provenance-aggregator`. Ensure it is installed in your environment.

#### Running Tests
Tests use `unittest` and mock the `provenance-aggregator` dependency, so they can run standalone.

```bash
export PYTHONPATH=$PYTHONPATH:$(pwd)/src
python3 tests/test_audit_reporting.py
```

## Status
Functional. Implements evidence assembly and report generation for JSON and HTML formats.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=audit-reporting
```

## Usage

```python
import audit_reporting
```

## Configuration

Configure report formats, templates, and evidence sources via CLI flags or
module configuration helpers.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.