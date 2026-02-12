from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import os
from pathlib import Path
from typing import IO, Any, Generator

from .exceptions import (
    DigestNotFoundError,
    InvalidDigestError,
    MetadataError,
    StorageError,
)


class CAS:
    """Filesystem-backed Content Addressable Storage (CAS).

    Implements a sharded storage structure:
    root/
      objects/
        aa/
          bbcc... (data file)
      meta/
        aa/
          bbcc...json (metadata file)
    """

    def __init__(self, root: Path) -> None:
        self.root = root
        self.objects = root / "objects"
        self.meta = root / "meta"
        
        # Ensure base directories exist
        try:
            self.objects.mkdir(parents=True, exist_ok=True)
            self.meta.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise StorageError(f"Could not initialize CAS root at {root}: {e}") from e

    @staticmethod
    def validate_digest(digest: str) -> None:
        """Validate that the digest is a valid hex string of appropriate length (sha256)."""
        if len(digest) != 64 or not all(c in "0123456789abcdef" for c in digest.lower()):
            raise InvalidDigestError(f"Invalid SHA256 digest format: {digest}")

    def _shard_path(self, base: Path, digest: str) -> Path:
        """Return the sharded path for a given digest."""
        self.validate_digest(digest)
        # Sharding: first 2 chars as subdirectory
        return base / digest[:2] / digest[2:]

    def _ensure_parent(self, path: Path) -> None:
        """Ensure the parent directory of the path exists."""
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise StorageError(f"Failed to create directory {path.parent}: {e}") from e

    def _calculate_digest_and_write(self, input_stream: IO[bytes], output_path: Path) -> str:
        """Read from input_stream, write to output_path, and calculate SHA256 digest simultaneously."""
        hasher = hashlib.sha256()
        try:
            with output_path.open("wb") as f_out:
                while True:
                    chunk = input_stream.read(65536)  # 64KB chunks
                    if not chunk:
                        break
                    hasher.update(chunk)
                    f_out.write(chunk)
        except OSError as e:
            raise StorageError(f"Failed to write data: {e}") from e
            
        return hasher.hexdigest()

    def put_file(self, file_path: Path, metadata: dict[str, Any] | None = None) -> str:
        """Store a file in the CAS."""
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Use a temporary file in the same filesystem to ensure atomic move works
        # We put it in root/.tmp if possible, or system temp
        tmp_dir = self.root / ".tmp"
        try:
            tmp_dir.mkdir(exist_ok=True)
        except OSError:
            pass # Fallback to standard temp if we can't create .tmp in root
            
        try:
            with tempfile.NamedTemporaryFile(dir=tmp_dir if tmp_dir.exists() else None, delete=False) as tmp:
                tmp_path = Path(tmp.name)
            
            with file_path.open("rb") as f_in:
                digest = self._calculate_digest_and_write(f_in, tmp_path)
            
            # Move data to final location
            dest_path = self._shard_path(self.objects, digest)
            if not dest_path.exists():
                self._ensure_parent(dest_path)
                shutil.move(str(tmp_path), str(dest_path))
            else:
                # Deduplication: File already exists
                tmp_path.unlink(missing_ok=True)

            # Handle Metadata
            if metadata is not None:
                self._write_metadata(digest, metadata)

            return digest

        except Exception as e:
            # Cleanup temp file on failure
            if 'tmp_path' in locals() and tmp_path.exists():
                try:
                    tmp_path.unlink()
                except OSError:
                    pass
            if isinstance(e, (StorageError, InvalidDigestError)):
                raise
            raise StorageError(f"Failed to put file {file_path}: {e}") from e

    def put_bytes(self, data: bytes, metadata: dict[str, Any] | None = None) -> str:
        """Store bytes in the CAS."""
        # For bytes, we can hash directly first (in memory) to check existence
        # before writing, but consistent path is to stream it via the generic writer
        # to reuse the atomic write logic.
        
        # However, for pure bytes, we can optimize:
        digest = hashlib.sha256(data).hexdigest()
        dest_path = self._shard_path(self.objects, digest)
        
        if not dest_path.exists():
            self._ensure_parent(dest_path)
            # Write to temp and move
            tmp_dir = self.root / ".tmp"
            try:
                tmp_dir.mkdir(exist_ok=True)
            except OSError:
                pass

            try:
                with tempfile.NamedTemporaryFile(dir=tmp_dir if tmp_dir.exists() else None, delete=False) as tmp:
                    tmp_path = Path(tmp.name)
                    tmp.write(data)
                    tmp.close()
                    shutil.move(str(tmp_path), str(dest_path))
            except OSError as e:
                raise StorageError(f"Failed to store bytes: {e}") from e

        if metadata is not None:
            self._write_metadata(digest, metadata)
            
        return digest

    def _write_metadata(self, digest: str, metadata: dict[str, Any]) -> None:
        """Write metadata for a given digest."""
        meta_path = self._shard_path(self.meta, digest).with_suffix(".json")
        self._ensure_parent(meta_path)
        try:
            with meta_path.open("w", encoding="utf-8") as f:
                json.dump(metadata, f, sort_keys=True, indent=2)
        except (OSError, TypeError, ValueError) as e:
            raise MetadataError(f"Failed to write metadata for {digest}: {e}") from e

    def get_file(self, digest: str, dest: Path) -> None:
        """Retrieve a file from CAS and write it to dest."""
        src_path = self._shard_path(self.objects, digest)
        if not src_path.exists():
            raise DigestNotFoundError(f"Object {digest} not found")
        
        try:
            shutil.copyfile(src_path, dest)
        except OSError as e:
            raise StorageError(f"Failed to retrieve object to {dest}: {e}") from e

    def get_bytes(self, digest: str) -> bytes:
        """Retrieve object content as bytes. Warning: Reads entire file into memory."""
        src_path = self._shard_path(self.objects, digest)
        if not src_path.exists():
            raise DigestNotFoundError(f"Object {digest} not found")
        
        try:
            return src_path.read_bytes()
        except OSError as e:
            raise StorageError(f"Failed to read object {digest}: {e}") from e

    def metadata(self, digest: str) -> dict[str, Any] | None:
        """Retrieve metadata for a digest."""
        self.validate_digest(digest)
        # Try sharded path
        meta_path = self._shard_path(self.meta, digest).with_suffix(".json")
        
        if not meta_path.exists():
            # Fallback for backward compatibility? 
            # If we strictly enforce sharding now, we assume migration happened or new store.
            # Let's check non-sharded path just in case we are running against old data?
            # User instruction: "Ensure this module is fully implemented... production-ready".
            # Cleanest approach is strictly enforcing the new structure.
            return None
            
        try:
            with meta_path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            raise MetadataError(f"Failed to read metadata for {digest}: {e}") from e

    def delete(self, digest: str) -> None:
        """Delete an object and its metadata."""
        self.validate_digest(digest)
        try:
            obj_path = self._shard_path(self.objects, digest)
            if obj_path.exists():
                obj_path.unlink()
                # Optional: remove empty parent directory
                try:
                    obj_path.parent.rmdir()
                except OSError:
                    pass # Directory not empty

            meta_path = self._shard_path(self.meta, digest).with_suffix(".json")
            if meta_path.exists():
                meta_path.unlink()
                try:
                    meta_path.parent.rmdir()
                except OSError:
                    pass
        except OSError as e:
            raise StorageError(f"Failed to delete {digest}: {e}") from e

    def exists(self, digest: str) -> bool:
        """Check if an object exists in the store."""
        try:
            self.validate_digest(digest)
            return self._shard_path(self.objects, digest).exists()
        except InvalidDigestError:
            return False

    def list(self) -> Generator[str, None, None]:
        """List all object digests in the store."""
        # We need to walk the objects directory because of sharding
        if not self.objects.exists():
            return

        for child in self.objects.iterdir():
            if child.is_dir():
                # Expecting 2-char directories
                for obj in child.iterdir():
                    if obj.is_file():
                        # digest is dirname + filename
                        yield child.name + obj.name