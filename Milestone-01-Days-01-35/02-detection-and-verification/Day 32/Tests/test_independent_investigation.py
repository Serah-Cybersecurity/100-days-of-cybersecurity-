import tempfile
import unittest
from pathlib import Path
from src.day32.independent_investigation import run_independent_investigation


class TestIndependentInvestigation(unittest.TestCase):
    def test_independent_lab_b_pipeline_handles_edge_cases_and_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            findings_dir = Path(tmp) / "findings"
            summary = run_independent_investigation(
                Path("data/training/day32/independent"),
                findings_dir,
                time_window_seconds=10.0,
            )
            self.assertEqual(summary["valid_record_count"], 12)
            self.assertEqual(summary["quarantined_record_count"], 2)
            self.assertEqual(summary["maliciousness_verdict"], "NOT_DETERMINED")
            self.assertTrue((findings_dir / "independent_timeline.csv").exists())
            self.assertTrue((findings_dir / "independent_correlations.json").exists())
            self.assertTrue((findings_dir / "independent_summary.json").exists())
            self.assertTrue((findings_dir / "independent_report.md").exists())


if __name__ == "__main__":
    unittest.main()
