import json
from pathlib import Path
import unittest


class TestDay34Section11Artifacts(unittest.TestCase):
    def setUp(self):
        repo_root = Path(__file__).resolve().parents[2]
        self.data_dir = repo_root / "data" / "training" / "day34"
        self.docs_dir = repo_root / "docs" / "day34"
        self.reports_dir = repo_root / "reports" / "day34"

    def test_alert_and_jsonl_streams_are_valid(self):
        alert = json.loads((self.data_dir / "alert.json").read_text(encoding="utf-8"))
        self.assertEqual(alert["alert_id"], "NS-D34-001")
        self.assertEqual(alert["case_id"], "NS-CASE-034-001")

        jsonl_names = [
            "identity_events.jsonl",
            "endpoint_events.jsonl",
            "network_events.jsonl",
            "file_observations.jsonl",
            "sensor_health.jsonl",
        ]
        for name in jsonl_names:
            lines = (self.data_dir / name).read_text(encoding="utf-8").splitlines()
            self.assertGreater(len(lines), 0, f"{name} should not be empty")
            for idx, line in enumerate(lines, start=1):
                self.assertNotEqual(line.strip(), "", f"Blank line in {name}:{idx}")
                obj = json.loads(line)
                self.assertIsInstance(obj, dict)
                self.assertIn("event_id", obj)

    def test_section11_docs_and_reports_exist(self):
        for rel in [
            self.docs_dir / "case-brief.md",
            self.docs_dir / "hypotheses.md",
            self.docs_dir / "entity-links.md",
            self.docs_dir / "evidence-inventory.md",
            self.docs_dir / "decision-log.md",
            self.reports_dir / "timeline.csv",
            self.reports_dir / "case-report.md",
            self.reports_dir / "analyst-handoff.md",
        ]:
            self.assertTrue(rel.exists(), f"Missing expected artifact: {rel}")
            self.assertGreater(rel.stat().st_size, 0, f"Empty artifact: {rel}")


if __name__ == "__main__":
    unittest.main()
