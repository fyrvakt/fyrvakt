"""Local content-addressed storage for exact upstream document bytes."""

import hashlib
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile


class RawDocumentIntegrityError(ValueError):
    """The stored document does not match its digest."""


class RawDocumentStore:
    """Store and verify raw documents under a trusted local directory."""

    def __init__(self, root: Path) -> None:
        self._directory = root / "raw" / "sha256"

    def put(self, document: bytes) -> str:
        """Store the exact bytes and return their lowercase SHA-256 digest."""
        digest = hashlib.sha256(document).hexdigest()
        destination = self._directory / digest
        try:
            self.get(digest)
        except FileNotFoundError:
            pass
        else:
            return digest

        self._directory.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self._directory, prefix=".pending-") as temporary:
            temporary.write(document)
            temporary.flush()
            os.fsync(temporary.fileno())
            try:
                # Publish complete bytes atomically without replacing another writer's file.
                os.link(temporary.name, destination)
            except FileExistsError:
                self.get(digest)
        return digest

    def get(self, digest: str) -> bytes:
        """Read exact bytes and reject content that fails verification."""
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("raw document digest must be a lowercase SHA-256 digest")
        document = (self._directory / digest).read_bytes()
        if hashlib.sha256(document).hexdigest() != digest:
            raise RawDocumentIntegrityError(f"raw document digest mismatch: {digest}")
        return document
