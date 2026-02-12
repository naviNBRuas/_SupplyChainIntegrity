"""Vulnerability feed integration."""
from .models import Advisory, MatchResult
from .scanner import scan_sbom

__all__ = ["Advisory", "MatchResult", "scan_sbom"]
