"""Local document storage outside the public web root.

A storage key is server-generated (UUID-based); user-supplied filenames never
determine a filesystem path. Path traversal is impossible by construction.
"""

from __future__ import annotations

from pathlib import Path
from uuid import UUID


class LocalDocumentStore:
    """Store original PDFs under a configured data directory."""

    def __init__(self, data_dir: Path) -> None:
        self._root = data_dir / "documents"
        self._root.mkdir(parents=True, exist_ok=True)

    def key_for(self, document_id: UUID, safe_filename: str) -> str:
        """Return a safe, opaque storage key."""
        return f"{document_id.hex}/{safe_filename}"

    def path_for(self, storage_key: str) -> Path:
        """Resolve a storage key to a path, rejecting traversal attempts."""
        candidate = (self._root / storage_key).resolve()
        if not candidate.is_relative_to(self._root.resolve()):
            raise ValueError("Invalid storage key")
        return candidate

    def write(self, storage_key: str, data: bytes) -> Path:
        path = self.path_for(storage_key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def read(self, storage_key: str) -> bytes:
        return self.path_for(storage_key).read_bytes()

    def delete(self, storage_key: str) -> bool:
        """Delete the original file. Returns False when it was already absent."""
        path = self.path_for(storage_key)
        if not path.exists():
            return False
        path.unlink()
        parent = path.parent
        if parent.is_dir() and not any(parent.iterdir()):
            parent.rmdir()
        return True
