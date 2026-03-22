from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from baseball_scraper.sources import CHECKLIST_SOURCES, SOURCE_BY_KEY, cache_path


class ChecklistSourceRegistryTests(unittest.TestCase):
    def test_registry_has_six_sources_in_stable_order(self) -> None:
        self.assertEqual(
            [source.key for source in CHECKLIST_SOURCES],
            [
                "2022_topps",
                "2022_topps_update",
                "2023_topps",
                "2023_topps_update",
                "2024_topps",
                "2024_topps_update",
            ],
        )

    def test_sources_have_unique_urls_and_cache_filenames(self) -> None:
        urls = [source.url for source in CHECKLIST_SOURCES]
        cache_filenames = [source.cache_filename for source in CHECKLIST_SOURCES]

        self.assertEqual(len(urls), len(set(urls)))
        self.assertEqual(len(cache_filenames), len(set(cache_filenames)))

    def test_registry_distinguishes_base_and_update_series(self) -> None:
        base_sources = [source for source in CHECKLIST_SOURCES if source.series == "Base Set"]
        update_sources = [
            source for source in CHECKLIST_SOURCES if source.series == "Update Series"
        ]

        self.assertEqual({source.season for source in base_sources}, {2022, 2023, 2024})
        self.assertEqual({source.season for source in update_sources}, {2022, 2023, 2024})
        self.assertEqual(len(base_sources), 3)
        self.assertEqual(len(update_sources), 3)

    def test_cache_path_uses_source_filename(self) -> None:
        source = SOURCE_BY_KEY["2024_topps_update"]
        self.assertEqual(
            cache_path(Path("data/raw/checklists"), source),
            Path("data/raw/checklists/2024_topps_update.html"),
        )


if __name__ == "__main__":
    unittest.main()

