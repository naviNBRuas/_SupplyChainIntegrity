from typing import List
from .models import ArtifactProfile, RiskScore, RiskFactor

class RiskScoringEngine:
    """
    Engine to calculate normalized risk scores for supply chain artifacts.
    """

    def calculate_score(self, profile: ArtifactProfile) -> RiskScore:
        if not profile.factors:
            return RiskScore.from_score(0.0, {})

        total_weight = sum(f.weight for f in profile.factors)
        if total_weight == 0:
            # If all weights are zero, treat them as equal weights
            equal_weight = 1.0 / len(profile.factors)
            weighted_sum = sum(f.score * equal_weight for f in profile.factors)
        else:
            # Normalize scores based on weights
            weighted_sum = sum((f.score * f.weight) for f in profile.factors) / total_weight

        breakdown = {f.name: f.score for f in profile.factors}
        
        return RiskScore.from_score(round(weighted_sum, 2), breakdown)

    def add_standard_factors(self, profile: ArtifactProfile, raw_data: dict) -> ArtifactProfile:
        """
        Helper to map raw security/health data into RiskFactors based on internal logic.
        (To be expanded in rules.py)
        """
        # Placeholder for automated factor generation
        return profile
