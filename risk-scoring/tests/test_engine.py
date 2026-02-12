import pytest
from risk_scoring.models import ArtifactProfile, RiskFactor, RiskLevel
from risk_scoring.engine import RiskScoringEngine
from risk_scoring.rules import evaluate_vulnerabilities, evaluate_maintenance_health

def test_maintenance_health_rule():
    # Fresh project
    factor = evaluate_maintenance_health(last_commit_days=0, open_issues=0)
    assert factor.score == 0.0
    
    # Year old project
    factor = evaluate_maintenance_health(last_commit_days=365, open_issues=0)
    assert factor.score == 60.0
    
    # Backlogged project
    factor = evaluate_maintenance_health(last_commit_days=0, open_issues=100)
    assert factor.score == 40.0

def test_engine_basic_scoring():
    engine = RiskScoringEngine()
    factors = [
        RiskFactor(name="Test1", weight=0.5, score=100.0),
        RiskFactor(name="Test2", weight=0.5, score=0.0)
    ]
    profile = ArtifactProfile(name="test", version="1.0", type="test", factors=factors)
    
    result = engine.calculate_score(profile)
    assert result.overall_score == 50.0
    assert result.level == RiskLevel.MEDIUM

def test_engine_weight_normalization():
    engine = RiskScoringEngine()
    # Weights sum to 2.0, should be normalized to 1.0 total
    factors = [
        RiskFactor(name="A", weight=1.0, score=100.0),
        RiskFactor(name="B", weight=1.0, score=0.0)
    ]
    profile = ArtifactProfile(name="test", version="1.0", type="test", factors=factors)
    result = engine.calculate_score(profile)
    assert result.overall_score == 50.0

def test_engine_empty_factors():
    engine = RiskScoringEngine()
    profile = ArtifactProfile(name="test", version="1.0", type="test", factors=[])
    result = engine.calculate_score(profile)
    assert result.overall_score == 0.0
    assert result.level == RiskLevel.NONE

def test_vulnerability_rule():
    factor = evaluate_vulnerabilities(critical=1, high=0, medium=0, low=0)
    assert factor.score == 50.0
    
    factor_max = evaluate_vulnerabilities(critical=10, high=10, medium=0, low=0)
    assert factor_max.score == 100.0

def test_engine_weighted_scoring():
    engine = RiskScoringEngine()
    factors = [
        RiskFactor(name="CriticalRule", weight=0.8, score=100.0),
        RiskFactor(name="MinorRule", weight=0.2, score=10.0)
    ]
    profile = ArtifactProfile(name="test", version="1.0", type="test", factors=factors)
    
    result = engine.calculate_score(profile)
    # (100 * 0.8 + 10 * 0.2) / 1.0 = 80 + 2 = 82
    assert result.overall_score == 82.0
    assert result.level == RiskLevel.HIGH
