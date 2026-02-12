# Supply Chain Integrity Risk Scoring

A production-ready Python module for calculating security and health risk scores for software artifacts.

## Features

- **Weighted Scoring Engine**: Calculate aggregate risk based on configurable weights.
- **Pluggable Rules**: Standardized rules for vulnerabilities, maintenance, and licensing.
- **Robust Data Models**: Built with Pydantic for strict validation.
- **CLI Interface**: Easy integration with CI/CD pipelines.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

## Usage

### CLI

```bash
risk-score --name "example-pkg" --version "1.2.3" \
  --vulnerabilities '{"critical": 1, "high": 2}' \
  --license "GPL-3.0" \
  --last-commit-days 400
```

### Python API

```python
from risk_scoring import RiskScoringEngine, ArtifactProfile
from risk_scoring.rules import evaluate_vulnerabilities

engine = RiskScoringEngine()
factors = [
    evaluate_vulnerabilities(critical=1, high=0, medium=0, low=0)
]
profile = ArtifactProfile(name="my-pkg", version="1.0", type="pypi", factors=factors)
result = engine.calculate_score(profile)

print(f"Score: {result.overall_score}, Level: {result.level}")
```

## Risk Calculation Logic

- **Vulnerabilities (50% default weight)**: Penalties based on severity (Critical: 50, High: 20, etc.), capped at 100.
- **Maintenance (30% default weight)**: Linear penalty for inactivity (up to 365 days) and open issue backlog.
- **License (20% default weight)**: High risk for restrictive (GPL) or unknown licenses.

Scores are normalized to a 0-100 scale:
- 0-9: NONE
- 10-29: LOW
- 30-59: MEDIUM
- 60-84: HIGH
- 85-100: CRITICAL

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=risk-scoring
```

## Usage

```python
import risk_scoring
```

## Configuration

Configure scoring weights, rule sets, and thresholds via the scoring engine
configuration and CLI flags.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
