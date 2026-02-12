"""Secrets and config hygiene scanner."""
from .scanner import scan_path, Finding

__all__ = ["scan_path", "Finding"]
