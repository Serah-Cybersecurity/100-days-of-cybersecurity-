import tempfile
import unittest
from pathlib import Path
from tests.day32._helpers import pipeline_from_lines


class TestDuplicates(unittest.TestCase):
    def test_duplicate_event_id_within_same_source_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            r1 = {"schema_version":"1.0","source":"src_alpha","event_id":"DUP-99","event_type":"sensor_heartbeat","event_time":"2026-12-03T07:00:00Z","host":{"asset_id":"A-99","hostname":"H-99"},"sensor":{"sensor_id":"SENS-99","status":"healthy"},"provenance":{"record_origin":"synthetic"}}
            r2 = {"schema_version":"1.0","source":"src_alpha","event_id":"DUP-99","event_type":"sensor_heartbeat","event_time":"2026-12-03T07:01:00Z","host":{"asset_id":"A-99","hostname":"H-99"},"sensor":{"sensor_id":"SENS-99","status":"healthy"},"provenance":{"record_origin":"synthetic"}}
            norm, bad = pipeline_from_lines(Path(tmp), "dup.jsonl", [r1, r2])
            self.assertEqual(len(norm), 1)
            self.assertEqual(len(bad), 1)


if __name__ == "__main__":
    unittest.main()
