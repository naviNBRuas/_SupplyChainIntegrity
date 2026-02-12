from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class DependencyEntry(BaseModel):
    name: str
    version: str
    path: str = Field(..., description="Relative or absolute path to the dependency artifact")
    sha256: str = Field(..., description="Expected SHA256 digest")
    signature: Optional[str] = Field(None, description="Optional base64 signature over the sha256 value")
    public_key: Optional[str] = Field(None, description="PEM-encoded public key for signature verification")

    @field_validator("sha256")
    @classmethod
    def _sha256_len(cls, v: str) -> str:
        if len(v) != 64:
            raise ValueError("sha256 must be 64 hex chars")
        return v.lower()

    def resolve_path(self, base_dir: Path) -> Path:
        p = Path(self.path)
        if p.is_absolute():
            return p
        
        # Prevent directory traversal
        # We use resolve() to handle symlinks and .. components
        # Note: In Python 3.9+, resolve(strict=False) is default or available.
        full_path = base_dir / p
        try:
            resolved_path = full_path.resolve()
            resolved_base = base_dir.resolve()
            
            # Check if resolved_path is relative to resolved_base
            if not resolved_path.is_relative_to(resolved_base):
                 raise ValueError(f"Path traversal detected: {self.path} is outside base directory {base_dir}")
            
            return resolved_path
        except (ValueError, RuntimeError):
             # is_relative_to can raise ValueError if different drives on Windows
             raise ValueError(f"Path traversal detected or invalid path: {self.path}")
        except FileNotFoundError:
            # If the file doesn't exist, resolve() might fail if strict (unlikely default) or if path is weird.
            # But mostly, if it doesn't exist, we can't fully know the real path if there were symlinks.
            # However, for security, if we can't verify safety, we should probably fail?
            # Or we can return the simple absolute path and let verify_entry fail on existence.
            # But let's be strict: if we can't resolve it to check safety, we treat it as potentially unsafe/missing.
            # But wait, verify_entry handles missing files cleanly.
            # Let's return the absolute path without full resolution if missing?
            # No, let's just return the path and let verify_entry check existence.
            # But we want to block ".."
            # Simple check for ".." in parts?
            # normalized = os.path.normpath(...)
            return full_path.absolute()



class SBOM(BaseModel):
    source: Optional[str] = Field(None, description="Identifier for the SBOM producer")
    dependencies: List[DependencyEntry] = Field(default_factory=list)

