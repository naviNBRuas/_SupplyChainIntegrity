import pytest
from unittest.mock import Mock

from policy_engine import (
    Decision,
    EvaluationContext,
    Policy,
    Rule,
    evaluate,
)
from policy_engine.engine import PolicyEngine, RuleEvaluator

class FaultyEvaluator(RuleEvaluator):
    def evaluate(self, rule: Rule, ctx: EvaluationContext):
        raise RuntimeError("Something went wrong")

def test_evaluation_exception_handling():
    """Test that the engine handles exceptions raised by evaluators gracefully."""
    # Register a faulty evaluator for a temporary rule kind
    # We need to bypass pydantic validation for this test or use an existing kind
    
    # Let's use an existing kind but override the evaluator temporarily
    original_evaluator = PolicyEngine._evaluators["require_signature"]
    PolicyEngine.register("require_signature", FaultyEvaluator())
    
    try:
        policy = Policy(
            name="test-faulty",
            rules=[Rule(name="sig", kind="require_signature", params={})]
        )
        ctx = EvaluationContext()
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert len(decision.reasons) == 1
        assert "error during evaluation" in decision.reasons[0]
        assert "Something went wrong" in decision.reasons[0]
        
    finally:
        # Restore original evaluator
        PolicyEngine.register("require_signature", original_evaluator)

def test_unsupported_rule_runtime():
    """Test engine behavior when a rule passes validation but has no evaluator."""
    # This simulates a scenario where models.py allows a kind but engine doesn't have it registered.
    # We can force this by creating a Policy with model_construct to bypass validation,
    # or by temporarily removing an evaluator.
    
    # Let's remove an evaluator
    original_evaluator = PolicyEngine._evaluators.pop("require_signature")
    
    try:
        policy = Policy(
            name="test-unsupported",
            rules=[Rule(name="sig", kind="require_signature", params={})]
        )
        ctx = EvaluationContext(signature_envelope={"digest": "abc"})
        
        decision = evaluate(policy, ctx)
        
        assert decision.allow is False
        assert len(decision.reasons) == 1
        assert "unsupported rule" in decision.reasons[0]
        
    finally:
        # Restore
        PolicyEngine.register("require_signature", original_evaluator)
