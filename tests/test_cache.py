from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from baseball_scraper.cache import cache_all_sources, cache_source_page, load_manifest
from baseball_scraper.sources import CHECKLIST_SOURCES


class CacheTests(unittest.TestCase):
    def test_cache_miss_fetches_and_writes_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir)
            calls: list[str] = []

            def fetch_html(url: str) -> str:
                calls.append(url)
                return "<html><body><tr><a>1</a><a>Sample Player</a><a>Sample Team</a></tr></body></html>"

            page = cache_source_page(
                CHECKLIST_SOURCES[0],
                cache_dir=cache_dir,
                fetch_html=fetch_html,
            )

            self.assertEqual(calls, [CHECKLIST_SOURCES[0].url])
            self.assertTrue((cache_dir / CHECKLIST_SOURCES[0].cache_filename).exists())
            self.assertEqual(page.source_key, CHECKLIST_SOURCES[0].key)
            self.assertTrue(page.sha256)

    def test_cache_hit_skips_fetch_and_reuses_existing_html(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir)
            page_path = cache_dir / CHECKLIST_SOURCES[0].cache_filename
            page_path.parent.mkdir(parents=True, exist_ok=True)
            page_path.write_text("<html><body>cached</body></html>", encoding="utf-8")
            manifest_payload = {
                "version": 1,
                "generated_at": "2026-03-22T00:00:00+00:00",
                "pages": [
                    {
                        "source_key": CHECKLIST_SOURCES[0].key,
                        "url": CHECKLIST_SOURCES[0].url,
                        "cache_path": str(page_path),
                        "fetched_at": "2026-03-22T00:00:00+00:00",
                        "sha256": "abc123",
                    }
                ],
            }
            (cache_dir / "manifest.json").write_text(
                json.dumps(manifest_payload),
                encoding="utf-8",
            )

            def fetch_html(_: str) -> str:
                raise AssertionError("fetcher should not be called for a cache hit")

            page = cache_source_page(
                CHECKLIST_SOURCES[0],
                cache_dir=cache_dir,
                fetch_html=fetch_html,
            )

            self.assertEqual(page.sha256, "abc123")
            self.assertEqual(page.fetched_at, "2026-03-22T00:00:00+00:00")

    def test_manifest_records_all_sources(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir)

            def fetch_html(url: str) -> str:
                return f"<html><body><tr><a>1</a><a>{url}</a><a>Team</a></tr></body></html>"

            pages = cache_all_sources(cache_dir=cache_dir, fetch_html=fetch_html)
            manifest = load_manifest(cache_dir)

            self.assertEqual(len(pages), 6)
            self.assertEqual(len(manifest["sources"]), 6)
            self.assertEqual(
                [entry["source_key"] for entry in manifest["sources"]],
                [source.key for source in CHECKLIST_SOURCES],
            )


if __name__ == "__main__":
    unittest.main()
