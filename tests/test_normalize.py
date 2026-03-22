from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from baseball_scraper.normalize import normalize_player_name, normalize_record
from baseball_scraper.records import ParsedBaseCardRecord


class ChecklistNormalizationTests(unittest.TestCase):
    def test_html_entities_decode_to_readable_names(self) -> None:
        self.assertEqual(normalize_player_name("Juan &amp; Ana"), "Juan & Ana")

    def test_markup_and_whitespace_are_stripped_or_collapsed(self) -> None:
        self.assertEqual(
            normalize_player_name("  <span>Juan</span>\n\t Soto&nbsp;  "),
            "Juan Soto",
        )

    def test_structural_fields_do_not_change_during_normalization(self) -> None:
        parsed = ParsedBaseCardRecord(
            set_name="2024 Topps Update Series",
            season=2024,
            series="Update Series",
            card_number="US1",
            player_name_raw="  <span>Juan</span>&amp;Soto  ",
            source_key="2024_topps_update",
            source_url="https://baseballcardpedia.com/index.php/2024_Topps_Update",
        )

        normalized = normalize_record(parsed)

        self.assertEqual(normalized.set_name, parsed.set_name)
        self.assertEqual(normalized.season, parsed.season)
        self.assertEqual(normalized.series, parsed.series)
        self.assertEqual(normalized.card_number, parsed.card_number)
        self.assertEqual(normalized.player_name_raw, parsed.player_name_raw)
        self.assertEqual(normalized.source_key, parsed.source_key)
        self.assertEqual(normalized.source_url, parsed.source_url)
        self.assertEqual(normalized.player_name, "Juan&Soto")


if __name__ == "__main__":
    unittest.main()

