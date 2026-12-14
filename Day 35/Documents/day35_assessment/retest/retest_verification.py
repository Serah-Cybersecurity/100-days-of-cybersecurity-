from pathlib import Path
import sys
import unittest
from datetime import datetime, timezone

PARENT_DIR = str(Path(__file__).resolve().parent.parent)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from diagnostic_tracker import build_finding, summarize_section_scores


def to_utc_iso(ts_str: str) -> str:
    if not isinstance(ts_str, str) or not ts_str.strip():
        raise ValueError("Empty or non-string timestamp")
    cleaned = ts_str.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    parsed = datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None or parsed.tzinfo.utcoffset(parsed) is None:
        raise ValueError(f"Naive timestamp rejected: {ts_str}")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def same_process_instance(ev1: dict, ev2: dict) -> bool:
    # Requires matching host, durable ProcessGuid, and process creation timestamp—not PID alone
    return (
        ev1.get("host") == ev2.get("host")
        and ev1.get("process_guid") is not None
        and ev1.get("process_guid") == ev2.get("process_guid")
        and ev1.get("process_start_utc") == ev2.get("process_start_utc")
    )


class TestPart8Retest(unittest.TestCase):
    def test_utc_offset_conversion_and_naive_rejection(self) -> None:
        self.assertEqual(to_utc_iso("2026-12-14T15:00:00+03:00"), "2026-12-14T12:00:00Z")
        with self.assertRaises(ValueError):
            to_utc_iso("2026-12-14 15:00:00")

    def test_pid_reuse_rejected_when_process_guid_differs(self) -> None:
        earlier = {
            "host": "SRV-02",
            "pid": 8840,
            "process_guid": "{GUID-OLD}",
            "process_start_utc": "2026-12-14T08:00:00Z",
        }
        later_reused_pid = {
            "host": "SRV-02",
            "pid": 8840,
            "process_guid": "{GUID-NEW}",
            "process_start_utc": "2026-12-14T11:45:00Z",
        }
        self.assertFalse(same_process_instance(earlier, later_reused_pid))

    def test_tracker_enforces_retest_gate(self) -> None:
        with self.assertRaises(ValueError):
            build_finding(
                item_id="D-01",
                code="D04",
                error_detail="Matched on PID alone",
                prerequisite="Durable process identifiers",
                mastery_state="Independently demonstrated and verified",
                retest_passed=False,
            )
        summary = summarize_section_scores({"A": (10, 10), "B": (10, 10)})
        self.assertEqual(summary["total_earned"], 20)


if __name__ == "__main__":
    unittest.main()
