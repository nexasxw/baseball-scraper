from __future__ import annotations

import unittest

from baseball_scraper.csv_rows import (
    PARALLEL_LABELS,
    ExpandedBaseCardRow,
    expand_base_card_record,
)
from baseball_scraper.normalize import NormalizedBaseCardRecord


class CsvRowExpansionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.record = NormalizedBaseCardRecord(
            set_name="2024 Topps Baseball",
            season=2024,
            series="Base Set",
            card_number="123",
            player_name_raw="Shohei Ohtani",
            player_name="Shohei Ohtani",
            source_key="2024_topps",
            source_url="https://example.com/2024_topps",
        )

    def test_one_record_expands_into_five_rows(self) -> None:
        rows = expand_base_card_record(self.record)

        self.assertEqual(len(rows), 5)
        self.assertTrue(all(isinstance(row, ExpandedBaseCardRow) for row in rows))

    def test_parallel_labels_follow_the_fixed_context_order(self) -> None:
        rows = expand_base_card_record(self.record)

        self.assertEqual([row.parallel_label for row in rows], list(PARALLEL_LABELS))

    def test_identity_fields_are_preserved_across_all_parallel_rows(self) -> None:
        rows = expand_base_card_record(self.record)

        for row in rows:
            self.assertEqual(row.set_name, self.record.set_name)
            self.assertEqual(row.season, self.record.season)
            self.assertEqual(row.series, self.record.series)
            self.assertEqual(row.card_number, self.record.card_number)
            self.assertEqual(row.player_name_raw, self.record.player_name_raw)
            self.assertEqual(row.player_name, self.record.player_name)
            self.assertEqual(row.source_key, self.record.source_key)
            self.assertEqual(row.source_url, self.record.source_url)

if __name__ == "__main__":
    unittest.main()
