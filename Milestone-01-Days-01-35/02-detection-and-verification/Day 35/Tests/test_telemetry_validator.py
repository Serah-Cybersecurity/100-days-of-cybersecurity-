from pathlib import Path
import sys
import unittest

SRC_DIR = str(Path(__file__).resolve().parents[1] / "SRC")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from telemetry_validator import evaluate_group_change, normalize_record


class TestTelemetryAndDetection(unittest.TestCase):
    def test_positive_and_negative_event_types(self) -> None:
        proc = normalize_record({
            "timestamp": "2026-12-13T12:03:00+03:00",
            "host": "MR-WS01",
            "event_type": "process",
            "process_name": "reporter.exe",
            "process_pid": 4210,
        })
        self.assertEqual(proc["timestamp_utc"], "2026-12-13T09:03:00Z")
        self.assertEqual(proc["raw_timestamp"], "2026-12-13T12:03:00+03:00")

        net = normalize_record({
            "timestamp": "2026-12-13T09:05:00Z",
            "host": "MR-WS01",
            "event_type": "network",
            "src_ip": "10.10.1.20",
            "dst_ip": "198.51.100.10",
            "dst_port": 443,
        })
        self.assertEqual(net["dst_port"], 443)

    def test_missing_field_malformed_and_naive_timestamp(self) -> None:
        with self.assertRaises(ValueError):
            normalize_record({
                "timestamp": "2026-12-13 09:03:00",
                "host": "MR-WS01",
                "event_type": "process",
                "process_name": "reporter.exe",
                "process_pid": 4210,
            })
        with self.assertRaises(ValueError):
            normalize_record({
                "timestamp": "2026-12-13T09:03:00Z",
                "host": "MR-WS01",
                "event_type": "network",
                "src_ip": "10.10.1.20",
            })

    def test_group_change_positive_negative_boundary_and_duplicate(self) -> None:
        tickets = {
            "CHG-101": {
                "status": "approved",
                "target_group": "Administrators",
                "target_user": "ops-user",
                "window_start_utc": "2026-12-14T10:00:00Z",
                "window_end_utc": "2026-12-14T10:30:00Z",
            }
        }
        seen = set()

        r1 = evaluate_group_change(
            {
                "event_id": "E-1",
                "timestamp": "2026-12-14T10:10:00Z",
                "target_group": "Administrators",
                "target_user": "ops-user",
            },
            tickets,
            seen,
        )
        self.assertEqual(r1["status"], "flag_for_review")

        r2 = evaluate_group_change(
            {
                "event_id": "E-2",
                "timestamp": "2026-12-14T10:15:00Z",
                "target_group": "Administrators",
                "target_user": "ops-user",
                "change_id": "CHG-101",
            },
            tickets,
            seen,
        )
        self.assertEqual(r2["status"], "approved_change")

        r3 = evaluate_group_change(
            {
                "event_id": "E-3",
                "timestamp": "2026-12-14T10:30:01Z",
                "target_group": "Administrators",
                "target_user": "ops-user",
                "change_id": "CHG-101",
            },
            tickets,
            seen,
        )
        self.assertEqual(r3["status"], "flag_for_review")

        r4 = evaluate_group_change(
            {
                "event_id": "E-2",
                "timestamp": "2026-12-14T10:15:00Z",
                "target_group": "Administrators",
                "target_user": "ops-user",
                "change_id": "CHG-101",
            },
            tickets,
            seen,
        )
        self.assertEqual(r4["status"], "duplicate_ignored")


if __name__ == "__main__":
    unittest.main()