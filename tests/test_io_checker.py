import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from io_checker import check, load_rows  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


class TestIoChecker(unittest.TestCase):
    def test_clean_sample_has_no_errors(self):
        issues = check(load_rows(ROOT / "examples" / "sample_io.csv"))
        self.assertEqual([i for i in issues if i.level == "error"], [])

    def test_bad_sample_flags_duplicate_address(self):
        issues = check(load_rows(ROOT / "examples" / "bad_io.csv"))
        messages = " ".join(i.message for i in issues)
        self.assertIn("duplicate address X100", messages)
        self.assertIn("no signal name", messages)
        self.assertIn("no common PLC address pattern", messages)


if __name__ == "__main__":
    unittest.main()
