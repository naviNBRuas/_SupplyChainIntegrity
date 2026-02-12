from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class Advisory(BaseModel):
    id: str
    package: str
    affected_versions: List[str] = Field(default_factory=list)
    severity: str = "unknown"
    summary: Optional[str] = None


class MatchResult(BaseModel):
    component: str
    version: str
    advisory_id: str
    severity: str
    summary: Optional[str] = None
