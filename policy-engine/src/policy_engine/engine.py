from __future__ import annotations

import abc
import logging
from typing import Dict, List, Optional, Type

from .models import Decision, Policy, Rule

logger = logging.getLogger(__name__)


class EvaluationContext:
    def __init__(self, **kwargs):
        self.data = kwargs

    def get(self, key: str, default=None):
        return self.data.get(key, default)


class RuleEvaluator(abc.ABC):
    @abc.abstractmethod
    def evaluate(self, rule: Rule, ctx: EvaluationContext) -> tuple[bool, Optional[str]]:
        """
        Evaluate a rule against the context.
        Returns: (is_passing, reason_or_message)
        """
        pass


class RequireSignatureEvaluator(RuleEvaluator):
    def evaluate(self, rule: Rule, ctx: EvaluationContext) -> tuple[bool, Optional[str]]:
        sig = ctx.get("signature_envelope")
        if not sig:
            return False, f"rule {rule.name}: signature missing"
        return True, f"rule {rule.name}: signature present"


class RequireAttestationEvaluator(RuleEvaluator):
    def evaluate(self, rule: Rule, ctx: EvaluationContext) -> tuple[bool, Optional[str]]:
        att = ctx.get("attestation")
        if not att:
            return False, f"rule {rule.name}: attestation missing"
        return True, f"rule {rule.name}: attestation present"


class RequireTransparencyEvaluator(RuleEvaluator):
    def evaluate(self, rule: Rule, ctx: EvaluationContext) -> tuple[bool, Optional[str]]:
        proof = ctx.get("transparency_proof")
        if not proof:
            return False, f"rule {rule.name}: transparency proof missing"
        if not ctx.get("transparency_verified", False):
            return False, f"rule {rule.name}: transparency proof not verified"
        return True, f"rule {rule.name}: transparency verified"


class DenyVulnerableEvaluator(RuleEvaluator):
    def evaluate(self, rule: Rule, ctx: EvaluationContext) -> tuple[bool, Optional[str]]:
        vulns = ctx.get("vulnerabilities", [])
        if not vulns:
            return True, f"rule {rule.name}: no blocking vulnerabilities"

        severity_threshold = rule.params.get("severity", "any")
        if severity_threshold == "any":
            return False, f"rule {rule.name}: vulnerabilities detected"

        severity_levels = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        threshold_level = severity_levels.get(severity_threshold.lower(), 0)

        for v in vulns:
            v_severity = v.get("severity", "low").lower()
            if severity_levels.get(v_severity, 0) >= threshold_level:
                return False, f"rule {rule.name}: vulnerability {v.get('id')} severity {v.get('severity')}"

        return True, f"rule {rule.name}: no blocking vulnerabilities"


class RequireDigestMatchEvaluator(RuleEvaluator):
    def evaluate(self, rule: Rule, ctx: EvaluationContext) -> tuple[bool, Optional[str]]:
        expected = rule.params.get("expected_digest") or ctx.get("expected_digest")
        actual = ctx.get("artifact_digest")
        if not expected or not actual:
            return False, f"rule {rule.name}: digest not provided"
        if expected != actual:
            return False, f"rule {rule.name}: digest mismatch"
        return True, f"rule {rule.name}: digest matches"


class PolicyEngine:
    _evaluators: Dict[str, RuleEvaluator] = {
        "require_signature": RequireSignatureEvaluator(),
        "require_attestation": RequireAttestationEvaluator(),
        "require_transparency": RequireTransparencyEvaluator(),
        "deny_vulnerable": DenyVulnerableEvaluator(),
        "require_digest_match": RequireDigestMatchEvaluator(),
    }

    @classmethod
    def register(cls, kind: str, evaluator: RuleEvaluator):
        cls._evaluators[kind] = evaluator

    @classmethod
    def evaluate(cls, policy: Policy, ctx: EvaluationContext) -> Decision:
        reasons: List[str] = []
        for rule in policy.rules:
            evaluator = cls._evaluators.get(rule.kind)
            if not evaluator:
                logger.warning(f"Unsupported rule kind: {rule.kind}")
                # Fail closed on unsupported rules is safer for security policies
                return Decision(allow=False, reasons=[f"rule {rule.name}: unsupported rule"])

            try:
                ok, reason = evaluator.evaluate(rule, ctx)
            except Exception as e:
                logger.exception(f"Error evaluating rule {rule.name}")
                return Decision(allow=False, reasons=[f"rule {rule.name}: error during evaluation: {str(e)}"])

            if not ok:
                logger.info(f"Rule {rule.name} denied: {reason}")
                return Decision(allow=False, reasons=[reason or "rule failed"])
            if reason:
                reasons.append(reason)
        
        return Decision(allow=True, reasons=reasons)


def evaluate(policy: Policy, ctx: EvaluationContext) -> Decision:
    """Legacy entry point."""
    return PolicyEngine.evaluate(policy, ctx)