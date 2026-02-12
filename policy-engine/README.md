# Policy Engine

Admission and enforcement policies for builds and deployments (OPA/Rego or Cedar-based), gating artifacts based on attestations, signatures, SBOMs, and provenance.

## Scope
- Policy bundles evaluating signatures, attestations, SBOM contents, and transparency log inclusion.
- CLI/library to test and enforce policies in CI/CD and runtime admission.
- Pluggable decision outputs (allow/deny with reasons, structured reports).

## Integration
- Consumes attestations (build-attestation), signatures (artifact-signing), SBOMs (dependency-verifier / sbom-generator), and transparency proofs.
- Intended to power runtime-enforcement and CI gates.

## Install
```bash
pip install -e .
```

## CLI usage
```bash
policy-eval --policy policy.json --ctx context.json
```

Policy example:
```json
{
  "name": "prod-gate",
  "version": "1",
  "rules": [
    {"name": "sig", "kind": "require_signature"},
    {"name": "att", "kind": "require_attestation"},
    {"name": "trans", "kind": "require_transparency"}
  ]
}
```

Context example:
```json
{
  "signature_envelope": {...},
  "attestation": {...},
  "transparency_proof": {...},
  "transparency_verified": true
}
```

## Library usage
```python
from policy_engine import Policy, EvaluationContext, evaluate

policy = Policy.parse_raw(policy_json)
ctx = EvaluationContext(signature_envelope={...}, attestation={...})
decision = evaluate(policy, ctx)
if not decision.allow:
    raise Exception(f"Denied: {decision.reasons}")
```

## Extensibility
You can register custom rule evaluators:

```python
from policy_engine import PolicyEngine, RuleEvaluator, Rule, EvaluationContext

class MyCustomEvaluator(RuleEvaluator):
    def evaluate(self, rule: Rule, ctx: EvaluationContext):
        if ctx.get("my_custom_field") == "valid":
            return True, "valid"
        return False, "invalid"

PolicyEngine.register("my_custom_rule", MyCustomEvaluator())
```

## Status
Functional rule-based evaluation; extend with richer policy DSL (Rego/Cedar integration) as needed.

## Standalone Installation

```bash
pip install git+https://github.com/navinBRuas/_SupplyChainIntegrity#subdirectory=policy-engine
```

## Usage

```python
import policy_engine
```

## Configuration

Configure policy bundles, rule evaluators, and decision outputs via JSON policies
and CLI flags.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
