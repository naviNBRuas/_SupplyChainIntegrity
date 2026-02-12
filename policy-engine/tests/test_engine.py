"""Comprehensive unit tests for policy-engine module."""
import pytest
from pydantic import ValidationError

from policy_engine import (
    Decision,
    EvaluationContext,
    EvaluationError,
    InvalidPolicyError,
    Policy,
    PolicyEngineError,
    Rule,
    UnsupportedRuleError,
    evaluate,
)


class TestEvaluationContext:
    """Test evaluation context."""

    def test_context_creation(self):
        """Test creating context with kwargs."""
        ctx = EvaluationContext(
            signature_envelope={"digest": "abc"},
            attestation={"builder": "ci"},
        )
        
        assert ctx.get("signature_envelope") == {"digest": "abc"}
        assert ctx.get("attestation") == {"builder": "ci"}

    def test_context_get_default(self):
        """Test get with default value."""
        ctx = EvaluationContext(key="value")
        
        assert ctx.get("nonexistent", "default") == "default"
        assert ctx.get("key") == "value"


class TestRequireSignatureRule:
    """Test require_signature rule."""

    def test_require_signature_present(self):
        """Test rule passes when signature present."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="sig", kind="require_signature", params={})]
        )
        ctx = EvaluationContext(signature_envelope={"digest": "abc123"})
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is True
        assert any("signature present" in r for r in decision.reasons)

    def test_require_signature_missing(self):
        """Test rule fails when signature missing."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="sig", kind="require_signature", params={})]
        )
        ctx = EvaluationContext()
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert any("signature missing" in r for r in decision.reasons)


class TestRequireAttestationRule:
    """Test require_attestation rule."""

    def test_require_attestation_present(self):
        """Test rule passes when attestation present."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="att", kind="require_attestation", params={})]
        )
        ctx = EvaluationContext(attestation={"builder_id": "ci://test"})
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is True
        assert any("attestation present" in r for r in decision.reasons)

    def test_require_attestation_missing(self):
        """Test rule fails when attestation missing."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="att", kind="require_attestation", params={})]
        )
        ctx = EvaluationContext()
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert any("attestation missing" in r for r in decision.reasons)


class TestRequireTransparencyRule:
    """Test require_transparency rule."""

    def test_require_transparency_verified(self):
        """Test rule passes when transparency verified."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="trans", kind="require_transparency", params={})]
        )
        ctx = EvaluationContext(
            transparency_proof={"root": "abc"},
            transparency_verified=True
        )
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is True
        assert any("transparency verified" in r for r in decision.reasons)

    def test_require_transparency_missing_proof(self):
        """Test rule fails when proof missing."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="trans", kind="require_transparency", params={})]
        )
        ctx = EvaluationContext()
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert any("proof missing" in r for r in decision.reasons)

    def test_require_transparency_not_verified(self):
        """Test rule fails when proof not verified."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="trans", kind="require_transparency", params={})]
        )
        ctx = EvaluationContext(
            transparency_proof={"root": "abc"},
            transparency_verified=False
        )
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert any("not verified" in r for r in decision.reasons)


class TestDenyVulnerableRule:
    """Test deny_vulnerable rule."""

    def test_deny_vulnerable_none(self):
        """Test rule passes when no vulnerabilities."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="vuln", kind="deny_vulnerable", params={})]
        )
        ctx = EvaluationContext(vulnerabilities=[])
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is True
        assert any("no blocking vulnerabilities" in r for r in decision.reasons)

    def test_deny_vulnerable_any_severity(self):
        """Test rule fails when any vulnerability present."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="vuln", kind="deny_vulnerable", params={"severity": "any"})]
        )
        ctx = EvaluationContext(
            vulnerabilities=[
                {"id": "CVE-2023-1234", "severity": "low"}
            ]
        )
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert any("vulnerabilities detected" in r for r in decision.reasons)

    def test_deny_vulnerable_severity_filter(self):
        """Test rule filters by severity."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="vuln", kind="deny_vulnerable", params={"severity": "high"})]
        )
        
        # Low severity should pass
        ctx_low = EvaluationContext(
            vulnerabilities=[{"id": "CVE-1", "severity": "low"}]
        )
        decision_low = evaluate(policy, ctx_low)
        assert decision_low.allow is True
        
        # High severity should fail
        ctx_high = EvaluationContext(
            vulnerabilities=[{"id": "CVE-2", "severity": "critical"}]
        )
        decision_high = evaluate(policy, ctx_high)
        assert decision_high.allow is False

    def test_deny_vulnerable_multiple_vulns(self):
        """Test rule with multiple vulnerabilities."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="vuln", kind="deny_vulnerable", params={"severity": "high"})]
        )
        ctx = EvaluationContext(
            vulnerabilities=[
                {"id": "CVE-1", "severity": "low"},
                {"id": "CVE-2", "severity": "critical"},
            ]
        )
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False


class TestRequireDigestMatchRule:
    """Test require_digest_match rule."""

    def test_require_digest_match_success(self):
        """Test rule passes when digests match."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(
                name="digest",
                kind="require_digest_match",
                params={"expected_digest": "abc123"}
            )]
        )
        ctx = EvaluationContext(artifact_digest="abc123")
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is True
        assert any("digest matches" in r for r in decision.reasons)

    def test_require_digest_match_mismatch(self):
        """Test rule fails when digests don't match."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(
                name="digest",
                kind="require_digest_match",
                params={"expected_digest": "abc123"}
            )]
        )
        ctx = EvaluationContext(artifact_digest="xyz789")
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert any("mismatch" in r for r in decision.reasons)

    def test_require_digest_match_from_context(self):
        """Test rule uses expected_digest from context."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="digest", kind="require_digest_match", params={})]
        )
        ctx = EvaluationContext(
            expected_digest="abc123",
            artifact_digest="abc123"
        )
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is True

    def test_require_digest_match_missing(self):
        """Test rule fails when digest not provided."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[Rule(name="digest", kind="require_digest_match", params={})]
        )
        ctx = EvaluationContext()
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert any("not provided" in r for r in decision.reasons)


class TestMultipleRules:
    """Test policies with multiple rules."""

    def test_all_rules_pass(self):
        """Test policy allows when all rules pass."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[
                Rule(name="sig", kind="require_signature", params={}),
                Rule(name="att", kind="require_attestation", params={}),
                Rule(name="vuln", kind="deny_vulnerable", params={}),
            ]
        )
        ctx = EvaluationContext(
            signature_envelope={"digest": "abc"},
            attestation={"builder": "ci"},
            vulnerabilities=[]
        )
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is True
        assert len(decision.reasons) == 3

    def test_one_rule_fails(self):
        """Test policy denies when one rule fails."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[
                Rule(name="sig", kind="require_signature", params={}),
                Rule(name="att", kind="require_attestation", params={}),
                Rule(name="vuln", kind="deny_vulnerable", params={}),
            ]
        )
        ctx = EvaluationContext(
            signature_envelope={"digest": "abc"},
            # Missing attestation
            vulnerabilities=[]
        )
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert len(decision.reasons) == 1
        assert "attestation missing" in decision.reasons[0]

    def test_early_termination(self):
        """Test evaluation stops at first failure."""
        policy = Policy(
            name="test",
            version="1.0",
            rules=[
                Rule(name="sig", kind="require_signature", params={}),
                Rule(name="att", kind="require_attestation", params={}),
                Rule(name="trans", kind="require_transparency", params={}),
            ]
        )
        ctx = EvaluationContext()  # All missing
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        # Should fail on first rule
        assert len(decision.reasons) == 1


class TestEmptyPolicy:
    """Test edge cases with empty policies."""

    def test_empty_rules_list(self):
        """Test policy with no rules allows by default."""
        policy = Policy(name="test", version="1.0", rules=[])
        ctx = EvaluationContext()
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is True
        assert decision.reasons == []


class TestUnsupportedRule:
    """Test handling of unsupported rule types."""

    def test_unsupported_rule_kind(self):
        """Test unsupported rule kind fails validation."""
        with pytest.raises(ValidationError) as excinfo:
            Policy(
                name="test",
                version="1.0",
                rules=[Rule(name="unknown", kind="unknown_rule_type", params={})]
            )
        assert "rule kind must be one of" in str(excinfo.value)


class TestComplexScenarios:
    """Test complex real-world scenarios."""

    def test_production_deployment_policy(self):
        """Test comprehensive production policy."""
        policy = Policy(
            name="production",
            version="1.0",
            rules=[
                Rule(name="sig", kind="require_signature", params={}),
                Rule(name="att", kind="require_attestation", params={}),
                Rule(name="trans", kind="require_transparency", params={}),
                Rule(name="vuln", kind="deny_vulnerable", params={"severity": "high"}),
                Rule(name="digest", kind="require_digest_match", params={}),
            ]
        )
        
        # Valid artifact
        ctx_valid = EvaluationContext(
            signature_envelope={"digest": "abc123"},
            attestation={"builder": "ci://prod"},
            transparency_proof={"root": "xyz"},
            transparency_verified=True,
            vulnerabilities=[{"id": "CVE-1", "severity": "low"}],
            expected_digest="abc123",
            artifact_digest="abc123",
        )
        
        decision = evaluate(policy, ctx_valid)
        assert decision.allow is True

    def test_staging_deployment_policy(self):
        """Test relaxed staging policy."""
        policy = Policy(
            name="staging",
            version="1.0",
            rules=[
                Rule(name="sig", kind="require_signature", params={}),
                Rule(name="att", kind="require_attestation", params={}),
            ]
        )
        
        ctx = EvaluationContext(
            signature_envelope={"digest": "abc"},
            attestation={"builder": "ci://staging"},
        )
        
        decision = evaluate(policy, ctx)
        assert decision.allow is True


@pytest.fixture
def sample_policy():
    """Provide sample policy for testing."""
    return Policy(
        name="test-policy",
        version="1.0.0",
        rules=[
            Rule(name="require_sig", kind="require_signature", params={}),
        ]
    )
