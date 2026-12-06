import hashlib
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fyrvakt.raw_store import RawDocumentIntegrityError, RawDocumentStore


class RawDocumentStoreTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.store = RawDocumentStore(self.root)
        self.directory = self.root / "raw" / "sha256"
        self.document = b"upstream\r\n\xff\x00"
        self.digest = hashlib.sha256(self.document).hexdigest()
        self.path = self.directory / self.digest

    def test_preserves_exact_bytes_and_keeps_distinct_documents(self):
        self.assertEqual(self.store.put(self.document), self.digest)
        self.assertEqual(self.path.read_bytes(), self.document)
        other_digest = self.store.put(b"new generation")
        reopened = RawDocumentStore(self.root)
        self.assertEqual(reopened.get(self.digest), self.document)
        self.assertEqual(reopened.get(other_digest), b"new generation")
        self.assertEqual(len(list(self.directory.iterdir())), 2)

    def test_duplicate_does_not_replace_existing_file(self):
        self.store.put(self.document)
        with patch("fyrvakt.raw_store.os.link") as link:
            self.assertEqual(self.store.put(self.document), self.digest)
        link.assert_not_called()
        self.assertEqual(list(self.directory.iterdir()), [self.path])

    def test_corrupt_document_is_rejected_and_never_overwritten(self):
        self.store.put(self.document)
        self.path.write_bytes(b"corrupted")
        with self.assertRaises(RawDocumentIntegrityError):
            self.store.get(self.digest)
        with self.assertRaises(RawDocumentIntegrityError):
            self.store.put(self.document)
        self.assertEqual(self.path.read_bytes(), b"corrupted")

    def test_concurrent_publish_validates_the_winning_file(self):
        link = os.link

        def publish_twice(source, destination):
            link(source, destination)
            link(source, destination)

        with patch("fyrvakt.raw_store.os.link", side_effect=publish_twice):
            self.assertEqual(self.store.put(self.document), self.digest)
        self.assertEqual(self.store.get(self.digest), self.document)
        self.assertEqual(list(self.directory.iterdir()), [self.path])

    def test_failed_publish_cleans_up_temporary_file(self):
        with patch("fyrvakt.raw_store.os.link", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                self.store.put(self.document)
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_missing_document_and_invalid_digest(self):
        with self.assertRaises(FileNotFoundError):
            self.store.get(self.digest)
        for digest in ("../elsewhere", self.digest.upper(), self.digest + "\n"):
            with self.subTest(digest=digest), self.assertRaises(ValueError):
                self.store.get(digest)
