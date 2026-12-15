from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import resolve_model_path, split_gguf_shards, validate_gguf_shards


class ModelPathTests(unittest.TestCase):
    def test_second_shard_maps_to_first(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / "model-00001-of-00002.gguf"
            second = root / "model-00002-of-00002.gguf"
            first.write_bytes(b"")
            second.write_bytes(b"")
            self.assertEqual(resolve_model_path(second), first)
            self.assertEqual(split_gguf_shards(first), [first, second])
            self.assertEqual(validate_gguf_shards(first), [first, second])

    def test_missing_shard_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "model-00001-of-00002.gguf"
            first.write_bytes(b"")
            with self.assertRaises(FileNotFoundError):
                validate_gguf_shards(first)

    def test_directory_resolves_single_split_model(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / "model-00001-of-00002.gguf"
            second = root / "model-00002-of-00002.gguf"
            first.write_bytes(b"")
            second.write_bytes(b"")
            self.assertEqual(resolve_model_path(root), first)


if __name__ == "__main__":
    unittest.main()
