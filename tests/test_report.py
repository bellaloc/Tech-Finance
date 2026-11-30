import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


class ReportTests(unittest.TestCase):
    def test_synthetic_report(self):
        root = Path(__file__).resolve().parents[1]
        path = root / "data/demo_prices.csv"
        command = [sys.executable, "-m", "evaluation.report", str(path),
                   "--source", "fixture", "--symbol", "DEMO", "--currency", "synthetic",
                   "--retrieved", "not-applicable", "--adjustment", "none",
                   "--frequency", "daily", "--synthetic"]
        result = subprocess.run(command, cwd=root, capture_output=True, text=True, check=True)
        report = json.loads(result.stdout)
        self.assertEqual(report["data_kind"], "synthetic")
        self.assertEqual(report["normalized_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(report["observations"], 20)
        self.assertEqual(report["evaluation"]["test_count"], 4)
        self.assertEqual(set(report["evaluation"]["metrics"]),
                         {"persistence", "moving_average", "linear_regression"})
        again = subprocess.run(command, cwd=root, capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout, again.stdout)
        failed = subprocess.run(command[:3] + [str(root / "missing.csv")] + command[4:],
                                cwd=root, capture_output=True, text=True)
        self.assertNotEqual(failed.returncode, 0)
        self.assertEqual(failed.stdout, "")


if __name__ == "__main__":
    unittest.main()
