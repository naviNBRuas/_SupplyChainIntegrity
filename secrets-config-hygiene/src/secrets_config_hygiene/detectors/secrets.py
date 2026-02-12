from __future__ import annotations

import re
from pathlib import Path
from typing import List

from .base import BaseDetector, Finding

SECRET_PATTERNS = [
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("aws_secret_key", re.compile(r"(?i)aws(.{0,20})?(secret|access).{0,5}['\"]([A-Za-z0-9/+=]{40})['\"]")),
    ("generic_token", re.compile(r"(?i)(token|apikey|api_key)[\s:=\'\"]{1,5}([A-Za-z0-9-_]{20,})")),
    ("private_key", re.compile(r"-----BEGIN\s[A-Z\s]+\sPRIVATE\sKEY-----")),
]


class SecretDetector(BaseDetector):
    def check(self, file_path: Path, content: str) -> List[Finding]:
        findings: List[Finding] = []
        lines = content.splitlines()
        
        # Optimization: Scan the whole content first for quick rejection, 
        # but for line numbers we usually need to iterate lines or finditer with mapping.
        # Since we want accurate line numbers, let's iterate patterns on the whole text
        # and calculate line numbers from offsets.
        
        for kind, pattern in SECRET_PATTERNS:
            for match in pattern.finditer(content):
                snippet = match.group(0)
                start_index = match.start()
                # fast way to count newlines up to start_index
                line_number = content.count('\n', 0, start_index) + 1
                
                findings.append(Finding(
                    path=str(file_path),
                    kind=kind,
                    excerpt=snippet[:120],
                    line_number=line_number
                ))
        return findings
