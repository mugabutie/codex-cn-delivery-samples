from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from delivery_samples.normalize_records import (  # noqa: E402
    RecordValidationError,
    normalize_records,
)


class NormalizeRecordsTests(unittest.TestCase):
    def test_normalizes_and_keeps_latest_duplicate(self) -> None:
        rows = [
            {
                "Record ID": " a-2 ",
                "Updated At": "2026-07-01T08:00:00Z",
                "Display Name": " Older ",
                "Optional": " ",
            },
            {
                "Record ID": "a-1",
                "Updated At": "2026-07-02T08:00:00+00:00",
                "Display Name": "First",
                "Optional": "",
            },
            {
                "Record ID": "a-2",
                "Updated At": "2026-07-03T08:00:00Z",
                "Display Name": "Newest",
                "Optional": "kept",
            },
        ]

        result = normalize_records(rows)

        self.assertEqual(["a-1", "a-2"], [row["record_id"] for row in result])
        self.assertEqual("Newest", result[1]["display_name"])
        self.assertEqual("kept", result[1]["optional"])
        self.assertIsNone(result[0]["optional"])

    def test_rejects_missing_identifier(self) -> None:
        with self.assertRaisesRegex(RecordValidationError, "record_id"):
            normalize_records(
                [{"Record ID": "", "Updated At": "2026-07-01T00:00:00Z"}]
            )

    def test_rejects_invalid_timestamp(self) -> None:
        with self.assertRaisesRegex(RecordValidationError, "ISO-8601"):
            normalize_records(
                [{"Record ID": "a-1", "Updated At": "not-a-date"}]
            )

    def test_cli_writes_deterministic_json(self) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(SRC)
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "normalized.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "delivery_samples.normalize_records",
                    str(ROOT / "examples" / "input.csv"),
                    str(output),
                ],
                cwd=ROOT,
                env=env,
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(0, completed.returncode, completed.stderr)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(["acct-001", "acct-002"], [r["record_id"] for r in payload])
            self.assertEqual("Beta Updated", payload[1]["display_name"])


if __name__ == "__main__":
    unittest.main()
