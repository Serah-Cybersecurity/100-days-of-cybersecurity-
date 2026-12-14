import tempfile
import unittest
from pathlib import Path
from src.day32.build_timeline import reconstruct_timeline
from src.day32.investigate import detect_coverage_gaps
from tests.day32._helpers import pipeline_from_lines


class TestTimeline(unittest.TestCase):
    def test_out_of_order_timeline_and_missing_heartbeat_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            later = {"schema_version":"1.0","source":"ep_sim","event_id":"TL-2","event_type":"process_start","event_time":"2026-12-03T11:05:00Z","host":{"asset_id":"A-8","hostname":"H-8"},"user":{"id":"U-8","name":"u8"},"process":{"entity_id":"PR-2","pid":3002,"name":"b.exe"},"network":None,"provenance":{"record_origin":"synthetic"}}
            earlier = {"schema_version":"1.0","source":"ep_sim","event_id":"TL-1","event_type":"process_start","event_time":"2026-12-03T11:01:00Z","host":{"asset_id":"A-8","hostname":"H-8"},"user":{"id":"U-8","name":"u8"},"process":{"entity_id":"PR-1","pid":3001,"name":"a.exe"},"network":None,"provenance":{"record_origin":"synthetic"}}
            norm, _ = pipeline_from_lines(Path(tmp), "tl.jsonl", [later, earlier])
            tl = reconstruct_timeline(norm, [])
            self.assertEqual([x["event_id"] for x in tl], ["TL-1", "TL-2"])
            gaps = detect_coverage_gaps(norm)
            self.assertTrue(any("sensor_heartbeat" in g for g in gaps))


if __name__ == "__main__":
    unittest.main()
