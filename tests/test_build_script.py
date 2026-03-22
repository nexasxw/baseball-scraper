from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class BuildScriptTests(unittest.TestCase):
    def test_build_script_writes_parsed_and_normalized_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            parsed_output = Path(tmpdir) / "parsed.jsonl"
            normalized_output = Path(tmpdir) / "normalized.jsonl"

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/build_base_cards.py",
                    "--cache-dir",
                    "data/raw/checklists",
                    "--parsed-output",
                    str(parsed_output),
                    "--output",
                    str(normalized_output),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertIn("wrote 3030 parsed base-card rows", result.stdout)
            self.assertTrue(parsed_output.exists())
            self.assertTrue(normalized_output.exists())
            with parsed_output.open(encoding="utf-8") as handle:
                self.assertEqual(sum(1 for _ in handle), 3030)
            with normalized_output.open(encoding="utf-8") as handle:
                self.assertEqual(sum(1 for _ in handle), 3030)

            first_normalized = json.loads(normalized_output.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(first_normalized["player_name"], "Shohei Ohtani")
            self.assertNotIn("<", first_normalized["player_name"])
            self.assertNotIn("&", first_normalized["player_name"])


if __name__ == "__main__":
    unittest.main()
