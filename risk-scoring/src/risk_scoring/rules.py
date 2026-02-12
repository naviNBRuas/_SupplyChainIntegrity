from typing import List
from .models import RiskFactor

def evaluate_vulnerabilities(critical: int, high: int, medium: int, low: int) -> RiskFactor:
    """
    Scores vulnerabilities on a 0-100 scale where 100 is maximum risk.
    """
    # Simple linear penalty (capped at 100)
    score = (critical * 50) + (high * 20) + (medium * 5) + (low * 1)
    return RiskFactor(
        name="Vulnerabilities",
        weight=0.5,
        score=min(float(score), 100.0),
        description=f"Risk from known vulnerabilities (C:{critical}, H:{high}, M:{medium}, L:{low})"
    )

def evaluate_maintenance_health(last_commit_days: int, open_issues: int) -> RiskFactor:
    """
    Scores maintenance health. Higher days since commit = higher risk.
    """
    # 0 to 60 points based on inactivity
    # Linear penalty: 0 points at 0 days, 60 points at 365 days
    inactivity_score = min(float(last_commit_days) / 365 * 60, 60.0)
    
    # 0 to 40 points based on open issues (proxy for backlog/unresponsiveness)
    # Assume 100+ issues is high risk
    issue_score = min(float(open_issues) / 100 * 40, 40.0)
    
    score = inactivity_score + issue_score
    
    return RiskFactor(
        name="Maintenance",
        weight=0.3,
        score=round(score, 2),
        description=f"Project activity risk (last commit: {last_commit_days} days ago, open issues: {open_issues})"
    )

def evaluate_license(license_type: str) -> RiskFactor:
    """
    Scores license risk.
    """
    risky_licenses = ["GPL-3.0", "AGPL-3.0"]
    unknown_licenses = ["Unknown", "Proprietary"]
    
    score = 0.0
    if license_type in risky_licenses:
        score = 80.0
    elif license_type in unknown_licenses:
        score = 50.0
    
    return RiskFactor(
        name="License",
        weight=0.2,
        score=score,
        description=f"Legal risk for license: {license_type}"
    )
