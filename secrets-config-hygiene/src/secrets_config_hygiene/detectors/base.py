from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class Finding:
    path: str
    kind: str
    excerpt: str
    line_number: int | None = None


class BaseDetector(ABC):
    @abstractmethod
    def check(self, file_path: Path, content: str) -> List[Finding]:
        """Check a file for issues."""
        pass
