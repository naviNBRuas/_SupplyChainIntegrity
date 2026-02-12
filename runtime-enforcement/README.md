# Runtime Enforcement

Admission/runtime controls to ensure only verified, policy-compliant artifacts run (e.g., Kubernetes admission webhook or sidecar).

## Scope
- Admission checks for signatures, attestations, SBOM policy, transparency inclusion.
- Pluggable enforcement modes (block, warn, log-only).
- CLI/dev server for local testing.

## Integration
- Consumes policy-engine decisions and provenance-aggregator data.
- Works with artifact-signing and build-attestation outputs to gate deployments.

## Install
```bash
pip install -e .
```

## CLI usage
```bash
runtime-enforce --policy policy.json --evidence evidence.json --mode block
```
Supported modes: `block` (default), `warn`, `log`.

## Webhook usage
Starts a FastAPI server for admission control.

```bash
export POLICY_PATH=policy.json
export ENFORCEMENT_MODE=block
runtime-webhook
```
Or with `uvicorn` directly:
```bash
uvicorn runtime_enforcement.webhook:app --host 0.0.0.0 --port 8000
```

Endpoints:
- `POST /validate`: Accepts `{"evidence": {...}}`. Returns `{"allowed": bool, "decision": ...}`.
- `GET /health`: Health check.

## Library usage
```python
from runtime_enforcement import evaluate_admission, enforce, EnforcementMode
from policy_engine import Policy

policy = Policy.parse_raw(policy_json)
evidence = {"signature_envelope": {...}, "attestation": {...}}

decision = evaluate_admission(policy, evidence)
# Apply enforcement (raises RuntimeError if blocked)
enforce(decision, mode=EnforcementMode.BLOCK)
```

## Status
Functional evaluation pipeline with CLI and Webhook support.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=runtime-enforcement
```

## Usage

```python
import runtime_enforcement
```

## Configuration

Configure policy paths, enforcement mode, and evidence inputs via environment
variables, CLI flags, or webhook settings.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
