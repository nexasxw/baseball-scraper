from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from baseball_scraper.csv_writer import (
    CSV_COLUMNS,
    CSV_CONSTANTS,
    EXPECTED_MASTER_ROWS,
    format_csv_row,
    write_master_csv,
)
from baseball_scraper.csv_rows import ExpandedBaseCardRow
from baseball_scraper.normalize import NormalizedBaseCardRecord


class CsvWriterTests(unittest.TestCase):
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
        self.row = ExpandedBaseCardRow(
            set_name=self.record.set_name,
            season=self.record.season,
            series=self.record.series,
            card_number=self.record.card_number,
            player_name_raw=self.record.player_name_raw,
            player_name=self.record.player_name,
            source_key=self.record.source_key,
            source_url=self.record.source_url,
            parallel_index=1,
            parallel_label="Platinum 1/1",
        )

    def test_csv_column_order_matches_the_locked_contract(self) -> None:
        self.assertEqual(
            CSV_COLUMNS,
            (
                "Sport",
                "Brand",
                "Season",
                "Set_Name",
                "Card_Number",
                "Player_Name",
                "Parallel_Label",
                "Subset_Insert",
                "Status",
                "Cert_Number",
            ),
        )

    def test_csv_constants_are_fixed(self) -> None:
        self.assertEqual(
            CSV_CONSTANTS,
            {
                "Sport": "Baseball",
                "Brand": "Topps",
                "Subset_Insert": "Base",
                "Status": "Unsurfaced",
                "Cert_Number": "",
            },
        )

    def test_row_formatting_is_deterministic_and_explicit(self) -> None:
        expected = [
            "Baseball",
            "Topps",
            "2024",
            "2024 Topps Baseball",
            "123",
            "Shohei Ohtani",
            "Platinum 1/1",
            "Base",
            "Unsurfaced",
            "",
        ]

        self.assertEqual(format_csv_row(self.row), expected)
        self.assertEqual(format_csv_row(self.row), expected)

    def test_master_csv_writer_emits_header_and_expected_row_count(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "master.csv"
            written_rows = write_master_csv([self.record] * 3030, output_path)

            self.assertEqual(written_rows, EXPECTED_MASTER_ROWS)
            with output_path.open(encoding="utf-8", newline="") as handle:
                reader = csv.reader(handle)
                rows = list(reader)

            self.assertEqual(rows[0], list(CSV_COLUMNS))
            self.assertEqual(len(rows) - 1, EXPECTED_MASTER_ROWS)
            self.assertEqual(
                rows[1],
                [
                    "Baseball",
                    "Topps",
                    "2024",
                    "2024 Topps Baseball",
                    "123",
                    "Shohei Ohtani",
                    "Platinum 1/1",
                    "Base",
                    "Unsurfaced",
                    "",
                ],
            )


if __name__ == "__main__":
    unittest.main()
