import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e11e12"))
from pipeline import Failure, load_fixed_report


class FixedReportHashTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "report.json"
        self.payload = b'{"kind":"fixed-md","status":"SUCCEEDED"}\n'
        self.path.write_bytes(self.payload)
        self.sha = hashlib.sha256(self.payload).hexdigest()

    def test_matching_transfer_hash_is_accepted(self):
        self.assertEqual(load_fixed_report(self.path, self.sha)["kind"], "fixed-md")

    def test_changed_transfer_is_rejected(self):
        self.path.write_bytes(self.payload + b" ")
        with self.assertRaisesRegex(Failure, "changed during transfer"):
            load_fixed_report(self.path, self.sha)

    def test_malformed_digest_is_rejected(self):
        with self.assertRaisesRegex(Failure, "lowercase SHA-256"):
            load_fixed_report(self.path, "not-a-sha256")

    def test_legacy_fixed_report_without_transfer_hash_still_loads(self):
        self.assertEqual(load_fixed_report(self.path)["status"], "SUCCEEDED")

    def test_non_object_json_is_rejected(self):
        self.path.write_text("[]", encoding="utf-8")
        with self.assertRaisesRegex(Failure, "JSON object"):
            load_fixed_report(self.path)


if __name__ == "__main__":
    unittest.main()
