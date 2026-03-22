from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from baseball_scraper.parser import load_parsed_records_from_cache, parse_checklist_html, write_parsed_jsonl
from baseball_scraper.records import ParsedBaseCardRecord
from baseball_scraper.sources import CHECKLIST_SOURCES


class ParserTests(unittest.TestCase):
    def test_row_parses_to_expected_schema(self) -> None:
        html = """
        <html>
          <body>
            <div id="mw-content-text" class="mw-parser-output">
              <h1 id="Checklist">Checklist</h1>
              <ul style="list-style-type:none;">
                <li>1 Shohei Ohtani</li>
                <li>2 Craig Kimbrel</li>
              </ul>
            </div>
          </body>
        </html>
        """

        records = parse_checklist_html(html, CHECKLIST_SOURCES[0])
        self.assertEqual(
            records[0],
            ParsedBaseCardRecord(
                set_name=CHECKLIST_SOURCES[0].label,
                season=CHECKLIST_SOURCES[0].season,
                series=CHECKLIST_SOURCES[0].series,
                card_number="1",
                player_name_raw="Shohei Ohtani",
                source_key=CHECKLIST_SOURCES[0].key,
                source_url=CHECKLIST_SOURCES[0].url,
            ),
        )
        self.assertEqual(len(records), 2)

    def test_missing_rows_fail_loudly(self) -> None:
        html = "<html><body><p>No checklist rows here</p></body></html>"
        with self.assertRaises(ValueError):
            parse_checklist_html(html, CHECKLIST_SOURCES[0])

    def test_jsonl_writer_is_deterministic(self) -> None:
        records = [
            ParsedBaseCardRecord(
                set_name=CHECKLIST_SOURCES[0].label,
                season=CHECKLIST_SOURCES[0].season,
                series=CHECKLIST_SOURCES[0].series,
                card_number="1",
                player_name_raw="Shohei Ohtani",
                source_key=CHECKLIST_SOURCES[0].key,
                source_url=CHECKLIST_SOURCES[0].url,
            )
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "parsed.jsonl"
            write_parsed_jsonl(records, output_path)
            self.assertEqual(
                output_path.read_text(encoding="utf-8"),
                '{"card_number": "1", "player_name_raw": "Shohei Ohtani", "season": 2022, "series": "Base Set", "set_name": "2022 Topps Baseball", "source_key": "2022_topps", "source_url": "https://baseballcardpedia.com/index.php/2022_Topps"}\n',
            )

    def test_all_cached_pages_load(self) -> None:
        records = load_parsed_records_from_cache(Path("data/raw/checklists"))
        self.assertEqual(len(records), 3030)


if __name__ == "__main__":
    unittest.main()
