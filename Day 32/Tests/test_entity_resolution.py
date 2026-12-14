import tempfile
import unittest
from pathlib import Path
from src.day32.normalise_events import build_entity_indexes
from tests.day32._helpers import pipeline_from_lines


class TestEntityResolution(unittest.TestCase):
    def test_same_pid_different_start_and_entity_id_not_silently_merged(self):
        with tempfile.TemporaryDirectory() as tmp:
            p1 = {"schema_version":"1.0","source":"ep_test","event_id":"PID-1","event_type":"process_start","event_time":"2026-12-03T08:00:00Z","host":{"asset_id":"A-1","hostname":"H-1"},"user":{"id":"U-1","name":"u1"},"process":{"entity_id":"ENT-ALPHA","pid":7777,"name":"worker.exe"},"network":None,"provenance":{"record_origin":"synthetic"}}
            p2 = {"schema_version":"1.0","source":"ep_test","event_id":"PID-2","event_type":"process_start","event_time":"2026-12-03T09:30:00Z","host":{"asset_id":"A-1","hostname":"H-1"},"user":{"id":"U-1","name":"u1"},"process":{"entity_id":"ENT-BETA","pid":7777,"name":"worker.exe"},"network":None,"provenance":{"record_origin":"synthetic"}}
            norm, bad = pipeline_from_lines(Path(tmp), "pids.jsonl", [p1, p2])
            self.assertEqual(len(bad), 0)
            idx = build_entity_indexes(norm)
            self.assertEqual(len(idx["events_by_process_entity_id"]["ENT-ALPHA"]), 1)
            self.assertEqual(len(idx["events_by_process_entity_id"]["ENT-BETA"]), 1)


if __name__ == "__main__":
    unittest.main()
