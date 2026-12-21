"""Kiểm thử đơn vị cho utils/storage.py."""

import tempfile
import unittest
from pathlib import Path

from utils.storage import (
    build_cache_signature,
    file_fingerprint,
    load_cache_if_valid,
    load_json,
    save_cache,
    save_json,
)


class StorageTests(unittest.TestCase):
    def test_atomic_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "nested" / "index.json"
            payload = {
                "schema_version": 1,
                "centroids": [[0.5, 0.5], [1.0, 0.0]],
                "postings": {"0": ["video_001.mp4"], "1": ["video_002.mp4"]},
                "note": "Tiếng Việt UTF-8",
            }
            save_json(target, payload)
            self.assertEqual(load_json(target), payload)
            leftovers = [p for p in target.parent.iterdir() if p.name.endswith(".tmp")]
            self.assertEqual(leftovers, [])

    def test_failed_save_preserves_existing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "data.json"
            original = {"ok": True}
            save_json(target, original)

            with self.assertRaises(ValueError):
                save_json(target, {"bad": float("nan")})

            self.assertEqual(load_json(target), original)
            leftovers = [p for p in target.parent.iterdir() if p.name.endswith(".tmp")]
            self.assertEqual(leftovers, [])

    def test_load_and_save_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.json"
            with self.assertRaises(FileNotFoundError):
                load_json(missing)

            corrupt = Path(tmp) / "corrupt.json"
            corrupt.write_text("{broken", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_json(corrupt)

            list_json = Path(tmp) / "list.json"
            list_json.write_text("[1, 2, 3]", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_json(list_json)

            with self.assertRaises(ValueError):
                save_json(Path(tmp) / "bad.json", [1, 2, 3])

    def test_cache_invalidation_on_version_params_and_file_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video_file = root / "video_001.mp4"
            video_file.write_bytes(b"video-content-v1")
            cache_file = root / "cache" / "index.json"

            fp1 = {"video_001.mp4": file_fingerprint(video_file, include_hash=True)}
            sig1 = build_cache_signature(1, {"fps": 2, "k": 8}, fp1)
            data = {"centroids": [[0.1, 0.2]], "postings": {"0": ["video_001.mp4"]}}
            save_cache(cache_file, sig1, data)

            self.assertEqual(load_cache_if_valid(cache_file, sig1), data)

            sig_bad_version = build_cache_signature(2, {"fps": 2, "k": 8}, fp1)
            self.assertIsNone(load_cache_if_valid(cache_file, sig_bad_version))

            sig_bad_params = build_cache_signature(1, {"fps": 4, "k": 8}, fp1)
            self.assertIsNone(load_cache_if_valid(cache_file, sig_bad_params))

            video_file.write_bytes(b"video-content-v2-changed")
            fp2 = {"video_001.mp4": file_fingerprint(video_file, include_hash=True)}
            sig_changed_file = build_cache_signature(1, {"fps": 2, "k": 8}, fp2)
            self.assertIsNone(load_cache_if_valid(cache_file, sig_changed_file))


if __name__ == "__main__":
    unittest.main()
