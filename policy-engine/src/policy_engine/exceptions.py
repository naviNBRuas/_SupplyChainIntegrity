"""Custom exceptions for policy-engine module."""


class PolicyEngineError(Exception):
    """Base exception for policy-engine errors."""
    pass


class InvalidPolicyError(PolicyEngineError):
    """Raised when policy definition is invalid."""
    pass


class UnsupportedRuleError(PolicyEngineError):
    """Raised when rule kind is not supported."""
    pass


class EvaluationError(PolicyEngineError):
    """Raised when policy evaluation fails."""
    pass


class ContextError(PolicyEngineError):
    """Raised when evaluation context is missing required data."""
    pass
