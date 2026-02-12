import pytest
from unittest.mock import MagicMock
from runtime_enforcement.admission import evaluate_admission, enforce, EnforcementMode
from policy_engine.models import Decision, Policy
from policy_engine.engine import evaluate

def test_evaluate_admission():
    policy = Policy()
    evidence = {"foo": "bar"}
    
    # Setup mock behavior
    evaluate.return_value = Decision(allow=True)
    
    decision = evaluate_admission(policy, evidence)
    assert decision.allow is True
    evaluate.assert_called_once()

def test_enforce_block_allow():
    decision = Decision(allow=True)
    assert enforce(decision, EnforcementMode.BLOCK) is True

def test_enforce_block_deny():
    decision = Decision(allow=False, reasons=["bad signature"])
    with pytest.raises(RuntimeError) as exc:
        enforce(decision, EnforcementMode.BLOCK)
    assert "Admission denied" in str(exc.value)

def test_enforce_warn_deny():
    decision = Decision(allow=False, reasons=["bad signature"])
    # Should not raise
    assert enforce(decision, EnforcementMode.WARN) is True

def test_enforce_log_deny():
    decision = Decision(allow=False, reasons=["bad signature"])
    # Should not raise
    assert enforce(decision, EnforcementMode.LOG) is True
