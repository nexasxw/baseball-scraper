from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from baseball_scraper.cache import fetch_and_cache_checklists
from baseball_scraper.sources import CHECKLIST_SOURCES


class ChecklistCacheTests(unittest.TestCase):
    def test_cache_miss_fetches_and_writes_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_dir = Path(tmpdir)
            fetch_calls: list[str] = []

            def fetcher(source):
                fetch_calls.append(source.key)
                return f"<html><body>{source.key}</body></html>"

            pages = fetch_and_cache_checklists(cache_dir, fetcher=fetcher)

            self.assertEqual(fetch_calls, [source.key for source in CHECKLIST_SOURCES])
            self.assertEqual(len(pages), 6)

            for source in CHECKLIST_SOURCES:
                path = cache_dir / source.cache_filename
                self.assertTrue(path.exists())
                self.assertEqual(path.read_text(encoding="utf-8"), f"<html><body>{source.key}</body></html>")

            self.assertFalse(any(path.suffix == ".tmp" for path in cache_dir.iterdir()))

    def test_cache_hit_skips_network_and_reuses_stored_html_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_dir = Path(tmpdir)
            for source in CHECKLIST_SOURCES:
                (cache_dir / source.cache_filename).write_text(
                    f"<html><body>cached-{source.key}</body></html>",
                    encoding="utf-8",
                )

            def fetcher(_source):
                raise AssertionError("fetcher should not be called on cache hit")

            pages = fetch_and_cache_checklists(cache_dir, fetcher=fetcher)

            self.assertEqual(len(pages), 6)
            for source in CHECKLIST_SOURCES:
                self.assertEqual(
                    (cache_dir / source.cache_filename).read_text(encoding="utf-8"),
                    f"<html><body>cached-{source.key}</body></html>",
                )

    def test_manifest_records_six_sources_urls_paths_and_checksums(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_dir = Path(tmpdir)

            def fetcher(source):
                return f"<html><body>{source.key}</body></html>"

            pages = fetch_and_cache_checklists(cache_dir, fetcher=fetcher)
            manifest_path = cache_dir / "manifest.json"

            self.assertTrue(manifest_path.exists())
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

            self.assertEqual([entry["source_key"] for entry in manifest["pages"]], [source.key for source in CHECKLIST_SOURCES])
            self.assertEqual([entry["url"] for entry in manifest["pages"]], [source.url for source in CHECKLIST_SOURCES])
            self.assertEqual([entry["cache_path"] for entry in manifest["pages"]], [source.cache_filename for source in CHECKLIST_SOURCES])
            self.assertEqual([entry["sha256"] for entry in manifest["pages"]], [hashlib.sha256(f"<html><body>{source.key}</body></html>".encode("utf-8")).hexdigest() for source in CHECKLIST_SOURCES])
            self.assertEqual(len(pages), 6)


if __name__ == "__main__":
    unittest.main()
