from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, validator

class RiskLevel(str, Enum):
    NONE = "NONE"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class RiskFactor(BaseModel):
    name: str
    weight: float = Field(ge=0.0, le=1.0)
    score: float = Field(ge=0.0, le=100.0)
    description: Optional[str] = None

class ArtifactProfile(BaseModel):
    name: str
    version: str
    type: str  # e.g., "pypi", "npm", "vendor"
    factors: List[RiskFactor] = []
    metadata: Dict[str, str] = {}

class RiskScore(BaseModel):
    overall_score: float = Field(ge=0.0, le=100.0)
    level: RiskLevel
    factor_breakdown: Dict[str, float]

    @classmethod
    def from_score(cls, score: float, breakdown: Dict[str, float]) -> "RiskScore":
        if score < 10:
            level = RiskLevel.NONE
        elif score < 30:
            level = RiskLevel.LOW
        elif score < 60:
            level = RiskLevel.MEDIUM
        elif score < 85:
            level = RiskLevel.HIGH
        else:
            level = RiskLevel.CRITICAL
        
        return cls(overall_score=score, level=level, factor_breakdown=breakdown)
