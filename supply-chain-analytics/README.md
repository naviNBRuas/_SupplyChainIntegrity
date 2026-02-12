# Supply Chain Analytics

Analytics and reporting layer for supply-chain integrity signals (attestations, SBOMs, vulnerabilities, policy outcomes, and audit events).

## Features

- **Signal aggregation**: Combine provenance, SBOM, vuln feeds, and policy decisions.
- **Risk trends**: Track drift, exposure, and remediation over time.
- **Portfolio views**: Inventory-wide dashboards and KPIs.

## Usage

```python
from supply_chain_analytics import AnalyticsClient

client = AnalyticsClient()
report = client.generate_summary()
print(report)
```

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=supply-chain-analytics
```

## Usage

```python
import supply_chain_analytics
```

## Configuration

Configure data sources, aggregation windows, and report outputs via the analytics
client configuration and pipeline settings.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
