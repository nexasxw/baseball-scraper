from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from baseball_scraper.csv_writer import build_csv_rows, load_normalized_records
from baseball_scraper.normalize import NormalizedBaseCardRecord


class CsvValidationTests(unittest.TestCase):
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

    def test_build_rows_rejects_drifted_normalized_count(self) -> None:
        with self.assertRaises(ValueError) as context:
            build_csv_rows([self.record] * 3029)

        self.assertIn("unexpected normalized record count", str(context.exception))
        self.assertIn("expected 3030", str(context.exception))
        self.assertIn("got 3029", str(context.exception))

    def test_jsonl_loader_rejects_missing_required_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "normalized.jsonl"
            input_path.write_text(
                '{"set_name": "2024 Topps Baseball", "season": 2024, "series": "Base Set"}\n',
                encoding="utf-8",
            )

            with self.assertRaises(ValueError) as context:
                load_normalized_records(input_path)

        self.assertIn("invalid normalized record on line 1", str(context.exception))
        self.assertIn("card_number", str(context.exception))


if __name__ == "__main__":
    unittest.main()
