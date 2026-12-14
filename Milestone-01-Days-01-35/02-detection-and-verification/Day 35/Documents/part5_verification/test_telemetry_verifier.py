import unittest
from telemetry_verifier import parse_strict_utc, validate_and_normalize


def process_batch(records: list) -> dict:
    accepted = []
    quarantined = []
    seen_ids = set()

    for idx, rec in enumerate(records):
        try:
            norm = validate_and_normalize(rec)
            ev_id = norm["event_id"]
            if ev_id in seen_ids:
                quarantined.append({"index": idx, "reason": "duplicate_event_id", "raw": rec})
                continue
            seen_ids.add(ev_id)
            accepted.append(norm)
        except ValueError as exc:
            quarantined.append({"index": idx, "reason": str(exc), "raw": rec})

    return {"accepted": accepted, "quarantined": quarantined}


class TestTelemetryVerifier(unittest.TestCase):
    def test_valid_process_record_preserves_raw_and_normalizes_utc(self) -> None:
        rec = {
            "event_id": "E001",
            "timestamp": "2026-12-13T12:10:00+03:00",
            "host": "WS-001",
            "event_type": "process",
            "process_pid": 4210,
        }
        out = validate_and_normalize(rec)
        self.assertEqual(out["timestamp_utc"], "2026-12-13T09:10:00Z")
        self.assertEqual(out["raw_timestamp"], "2026-12-13T12:10:00+03:00")
        self.assertIsNone(out["optional_tag"])

    def test_alternative_network_event_does_not_require_process_pid(self) -> None:
        rec = {
            "event_id": "E002",
            "timestamp": "2026-12-13T09:15:00Z",
            "host": "GW-01",
            "event_type": "network",
            "src_ip": "10.0.0.5",
            "dst_ip": "198.51.100.20",
            "dst_port": 443,
        }
        out = validate_and_normalize(rec)
        self.assertEqual(out["event_type"], "network")
        self.assertEqual(out["timestamp_utc"], "2026-12-13T09:15:00Z")

    def test_missing_mandatory_field_raises_value_error(self) -> None:
        rec = {
            "event_id": "E003",
            "timestamp": "2026-12-13T09:20:00Z",
            "event_type": "process",
            "process_pid": 512,
        }
        with self.assertRaises(ValueError):
            validate_and_normalize(rec)

    def test_naive_and_malformed_timestamps_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_strict_utc("2026-12-13 09:10:00")
        with self.assertRaises(ValueError):
            parse_strict_utc("not-a-timestamp")

    def test_empty_and_mixed_batch_handles_duplicates_and_errors(self) -> None:
        empty_res = process_batch([])
        self.assertEqual(empty_res["accepted"], [])
        self.assertEqual(empty_res["quarantined"], [])

        batch = [
            {
                "event_id": "E010",
                "timestamp": "2026-12-13T09:00:00Z",
                "host": "WS-001",
                "event_type": "process",
                "process_pid": 100,
            },
            {
                "event_id": "E010",
                "timestamp": "2026-12-13T09:00:00Z",
                "host": "WS-001",
                "event_type": "process",
                "process_pid": 100,
            },
            {
                "event_id": "E011",
                "timestamp": "2026-12-13 09:05:00",
                "host": "WS-002",
                "event_type": "process",
                "process_pid": 200,
            },
        ]
        res = process_batch(batch)
        self.assertEqual(len(res["accepted"]), 1)
        self.assertEqual(len(res["quarantined"]), 2)
        self.assertEqual(res["quarantined"][0]["reason"], "duplicate_event_id")


if __name__ == "__main__":
    unittest.main()
