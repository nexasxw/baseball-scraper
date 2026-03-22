from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from baseball_scraper.parser import parse_cached_checklists, parse_checklist_html
from baseball_scraper.sources import CHECKLIST_SOURCES


class ChecklistParserTests(unittest.TestCase):
    def test_cached_pages_parse_into_expected_counts(self) -> None:
        expected_counts = {
            "2022_topps": 660,
            "2022_topps_update": 330,
            "2023_topps": 660,
            "2023_topps_update": 330,
            "2024_topps": 700,
            "2024_topps_update": 350,
        }
        cache_dir = Path("data/raw/checklists")

        for source in CHECKLIST_SOURCES:
            records = parse_checklist_html((cache_dir / source.cache_filename).read_text(encoding="utf-8"), source)
            self.assertEqual(len(records), expected_counts[source.key])
            self.assertTrue(all(record.source_key == source.key for record in records))
            self.assertTrue(all(record.source_url == source.url for record in records))
            self.assertTrue(all(record.set_name == source.label for record in records))
            self.assertTrue(all(record.season == source.season for record in records))
            self.assertTrue(all(record.series == source.series for record in records))

    def test_cached_pages_parse_the_expected_edge_cards(self) -> None:
        cache_dir = Path("data/raw/checklists")
        expectations = {
            "2022_topps": ("1", "Shohei Ohtani", "660", "Shohei Ohtani"),
            "2022_topps_update": ("US1", "Max Scherzer", "US330", "Freddie Freeman"),
            "2023_topps": ("1", "Juan Soto", "660", "Austin Riley"),
            "2023_topps_update": ("US1", "Luis Arraez", "US330", "JJ Bleday RC"),
            "2024_topps": ("1", "Ronald Acuña, Jr.", "700", "Jose Altuve"),
            "2024_topps_update": ("US1", "Juan Soto", "US350", "Elly De La Cruz RD"),
        }

        for source in CHECKLIST_SOURCES:
            records = parse_checklist_html((cache_dir / source.cache_filename).read_text(encoding="utf-8"), source)
            first_card, first_name, last_card, last_name = expectations[source.key]
            self.assertEqual((records[0].card_number, records[0].player_name_raw), (first_card, first_name))
            self.assertEqual((records[-1].card_number, records[-1].player_name_raw), (last_card, last_name))

    def test_missing_base_blocks_fail_loudly(self) -> None:
        source = CHECKLIST_SOURCES[0]
        html = "<html><body><ul style=\"list-style-type:none;\"><li>1 Foo Bar</li></ul></body></html>"
        with self.assertRaises(ValueError):
            parse_checklist_html(html, source)

    def test_parse_cached_checklists_reads_all_six_files(self) -> None:
        records = parse_cached_checklists(Path("data/raw/checklists"))
        self.assertEqual(len(records), 3030)


if __name__ == "__main__":
    unittest.main()

