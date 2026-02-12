import json
import sys
import argparse
from typing import List
from .models import ArtifactProfile, RiskFactor
from .engine import RiskScoringEngine
from .rules import evaluate_vulnerabilities, evaluate_maintenance_health, evaluate_license

def main():
    parser = argparse.ArgumentParser(description="Supply Chain Risk Scoring CLI")
    parser.add_argument("--name", required=True, help="Artifact name")
    parser.add_argument("--version", required=True, help="Artifact version")
    parser.add_argument("--vulnerabilities", help="JSON string of vulnerabilities {'critical': 0, 'high': 1...}")
    parser.add_argument("--license", help="License type (e.g., MIT, GPL-3.0)")
    parser.add_argument("--last-commit-days", type=int, help="Days since last commit")
    
    args = parser.parse_args()
    
    factors = []
    
    if args.vulnerabilities:
        v_data = json.loads(args.vulnerabilities)
        factors.append(evaluate_vulnerabilities(
            v_data.get('critical', 0),
            v_data.get('high', 0),
            v_data.get('medium', 0),
            v_data.get('low', 0)
        ))
    
    if args.license:
        factors.append(evaluate_license(args.license))
        
    if args.last_commit_days is not None:
        factors.append(evaluate_maintenance_health(args.last_commit_days, 0))

    profile = ArtifactProfile(
        name=args.name,
        version=args.version,
        type="generic",
        factors=factors
    )
    
    engine = RiskScoringEngine()
    result = engine.calculate_score(profile)
    
    output = {
        "artifact": profile.name,
        "version": profile.version,
        "overall_score": result.overall_score,
        "risk_level": result.level.value,
        "factors": result.factor_breakdown
    }
    
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
