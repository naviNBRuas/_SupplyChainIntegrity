from __future__ import annotations

import json
import logging
from enum import Enum
from typing import Any, Dict, Optional

from policy_engine.engine import EvaluationContext, evaluate
from policy_engine.models import Policy, Decision

logger = logging.getLogger(__name__)


class EnforcementMode(str, Enum):
    BLOCK = "block"
    WARN = "warn"
    LOG = "log"


def evaluate_admission(policy: Policy, evidence: Dict[str, Any]) -> Decision:
    """
    Evaluate the evidence against the policy.
    """
    ctx = EvaluationContext(**evidence)
    return evaluate(policy, ctx)


def enforce(decision: Decision, mode: EnforcementMode = EnforcementMode.BLOCK) -> bool:
    """
    Apply enforcement logic based on the decision and mode.
    Returns True if allowed (or allowed due to mode), False if blocked (though BLOCK raises exception).
    
    :raises RuntimeError: If mode is BLOCK and decision is denied.
    """
    if decision.allow:
        logger.info("Admission allowed.")
        return True

    msg = f"Admission denied: {decision.reasons}"
    
    if mode == EnforcementMode.BLOCK:
        logger.error(msg)
        raise RuntimeError(msg)
    elif mode == EnforcementMode.WARN:
        logger.warning(msg)
        return True  # Allowed but warned
    elif mode == EnforcementMode.LOG:
        logger.info(f"(Dry Run) {msg}")
        return True  # Allowed (dry run)
    
    return False