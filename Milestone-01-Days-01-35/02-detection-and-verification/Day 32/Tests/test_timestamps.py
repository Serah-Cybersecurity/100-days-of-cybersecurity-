import tempfile
import unittest
from pathlib import Path
from src.day32.validate_events import parse_utc_timestamp
from tests.day32._helpers import pipeline_from_lines


class TestTimestamps(unittest.TestCase):
    def test_utc_positive_and_negative_offsets_and_preservation(self):
        u = parse_utc_timestamp("2026-12-02T10:00:00Z")
        p = parse_utc_timestamp("2026-12-02T13:00:00+03:00")
        n = parse_utc_timestamp("2026-12-02T05:00:00-05:00")
        self.assertEqual(u, p)
        self.assertEqual(u, n)
        with tempfile.TemporaryDirectory() as tmp:
            late_rec = {"schema_version":"1.0","source":"ep_test","event_id":"EP-T-1","event_type":"process_start","event_time":"2026-12-03T12:00:00+02:00","ingestion_time":"2026-12-03T14:30:00Z","host":{"asset_id":"ASSET-T","hostname":"HOST-T"},"user":{"id":"U-1","name":"testuser"},"process":{"entity_id":"PROC-T-1","pid":2222,"name":"tool.exe"},"network":None,"provenance":{"record_origin":"synthetic"}}
            norm, bad = pipeline_from_lines(Path(tmp), "t.jsonl", [late_rec])
            self.assertEqual(len(bad), 0)
            self.assertEqual(norm[0]["event_time_original"], "2026-12-03T12:00:00+02:00")
            self.assertEqual(norm[0]["event_time_utc"], "2026-12-03T10:00:00Z")
            self.assertEqual(norm[0]["ingestion_time_utc"], "2026-12-03T14:30:00Z")

    def test_naive_and_malformed_timestamps_quarantined(self):
        with tempfile.TemporaryDirectory() as tmp:
            naive = {"schema_version":"1.0","source":"ep_test","event_id":"EP-T-2","event_type":"process_start","event_time":"2026-12-03T10:00:00","host":{"asset_id":"ASSET-T","hostname":"HOST-T"},"user":{"id":"U-1","name":"testuser"},"process":{"entity_id":"PROC-T-2","pid":2223,"name":"tool.exe"},"network":None,"provenance":{"record_origin":"synthetic"}}
            bad_ts = {"schema_version":"1.0","source":"ep_test","event_id":"EP-T-3","event_type":"process_start","event_time":"not-a-timestamp","host":{"asset_id":"ASSET-T","hostname":"HOST-T"},"user":{"id":"U-1","name":"testuser"},"process":{"entity_id":"PROC-T-3","pid":2224,"name":"tool.exe"},"network":None,"provenance":{"record_origin":"synthetic"}}
            norm, bad = pipeline_from_lines(Path(tmp), "bad_t.jsonl", [naive, bad_ts])
            self.assertEqual(len(norm), 0)
            self.assertEqual(len(bad), 2)


if __name__ == "__main__":
    unittest.main()
