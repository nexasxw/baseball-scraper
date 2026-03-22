from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class BuildScriptTests(unittest.TestCase):
    def test_build_script_writes_parsed_normalized_and_master_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            parsed_output = Path(tmpdir) / "parsed.jsonl"
            normalized_output = Path(tmpdir) / "normalized.jsonl"
            master_output = Path(tmpdir) / "master.csv"

            def run_build() -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    [
                        sys.executable,
                        "scripts/build_base_cards.py",
                        "--cache-dir",
                        "data/raw/checklists",
                        "--parsed-output",
                        str(parsed_output),
                        "--output",
                        str(normalized_output),
                        "--master-output",
                        str(master_output),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )

            first_result = run_build()
            first_master_bytes = master_output.read_bytes()
            second_result = run_build()
            second_master_bytes = master_output.read_bytes()

            self.assertIn("wrote 3030 parsed base-card rows", first_result.stdout)
            self.assertIn("wrote 3030 normalized base-card rows", first_result.stdout)
            self.assertIn("wrote 15150 master CSV rows", first_result.stdout)

            self.assertTrue(parsed_output.exists())
            self.assertTrue(normalized_output.exists())
            self.assertTrue(master_output.exists())
            with parsed_output.open(encoding="utf-8") as handle:
                self.assertEqual(sum(1 for _ in handle), 3030)
            with normalized_output.open(encoding="utf-8") as handle:
                self.assertEqual(sum(1 for _ in handle), 3030)
            with master_output.open(encoding="utf-8") as handle:
                self.assertEqual(sum(1 for _ in handle) - 1, 15150)

            first_normalized = json.loads(normalized_output.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(first_normalized["player_name"], "Shohei Ohtani")
            self.assertNotIn("<", first_normalized["player_name"])
            self.assertNotIn("&", first_normalized["player_name"])
            self.assertEqual(first_master_bytes, second_master_bytes)
            self.assertEqual(first_result.stdout, second_result.stdout)


if __name__ == "__main__":
    unittest.main()
