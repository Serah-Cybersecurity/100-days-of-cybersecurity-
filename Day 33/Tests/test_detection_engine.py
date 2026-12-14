import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from src.day33.detection_engine import evaluate_detection, load_jsonl, prepare_record


def make_ident(eid="ID-1", t="2026-12-01T09:00:00Z", asset="ASSET-001", user="S-1-5-21-1001", group="Privileged-Operators"):
    return {
        "event_id": eid,
        "source": "SYNTHETIC_IDENTITY_AUDIT",
        "event_type": "identity.privileged_group_added",
        "event_time": t,
        "ingestion_time": "2026-12-01T09:00:03Z",
        "host": {"asset_id": asset, "name": "NS-WKS-001"},
        "user": {"id": user},
        "group": {"name": group},
    }


def make_proc(eid="PR-1", t="2026-12-01T09:02:00Z", asset="ASSET-001", user="S-1-5-21-1001", pent="PROC-001", pid=4100, name="admin-console.exe"):
    return {
        "event_id": eid,
        "source": "SYNTHETIC_ENDPOINT",
        "event_type": "process.started",
        "event_time": t,
        "ingestion_time": "2026-12-01T09:02:02Z",
        "host": {"asset_id": asset, "name": "NS-WKS-001"},
        "user": {"id": user},
        "process": {"entity_id": pent, "pid": pid, "name": name},
    }


def make_net(eid="NE-1", t="2026-12-01T09:05:00Z", ing="2026-12-01T09:05:02Z", asset="ASSET-001", user="S-1-5-21-1001", pent="PROC-001", pid=4100, name="admin-console.exe", ip="198.51.100.24", port=443):
    return {
        "event_id": eid,
        "source": "SYNTHETIC_ENDPOINT_NETWORK",
        "event_type": "network.connection",
        "event_time": t,
        "ingestion_time": ing,
        "host": {"asset_id": asset, "name": "NS-WKS-001"},
        "user": {"id": user},
        "process": {"entity_id": pent, "pid": pid, "name": name},
        "network": {"destination": {"ip": ip, "port": port}},
    }


def positive_raw_events(net_time="2026-12-01T09:06:00Z", net_ingestion="2026-12-01T09:06:05Z"):
    return [
        make_ident("E-ID", "2026-12-01T09:00:00Z"),
        make_proc("E-PR", "2026-12-01T09:04:00Z"),
        make_net("E-NE", net_time, net_ingestion),
    ]


def prepare_all(raw_events):
    return [prepare_record(ev, idx + 1) for idx, ev in enumerate(raw_events)]


class TestNS033001Detection(unittest.TestCase):
    def test_t01_complete_positive_sequence_matches(self):
        cands = evaluate_detection(prepare_all(positive_raw_events()))
        self.assertEqual(len(cands), 1)
        self.assertEqual(cands[0]["source_event_ids"], ["E-ID", "E-PR", "E-NE"])
        self.assertEqual(cands[0]["conclusion"], "NOT_DETERMINED")

    def test_t02_missing_network_event_no_match(self):
        events = positive_raw_events()[:2]
        self.assertEqual(len(evaluate_detection(prepare_all(events))), 0)

    def test_t03_different_user_no_match(self):
        events = positive_raw_events()
        events[2]["user"]["id"] = "S-1-5-21-9999"
        self.assertEqual(len(evaluate_detection(prepare_all(events))), 0)

    def test_t04_different_asset_no_match(self):
        events = positive_raw_events()
        events[1]["host"]["asset_id"] = "ASSET-002"
        self.assertEqual(len(evaluate_detection(prepare_all(events))), 0)

    def test_t05_different_process_entity_lookalike_no_match(self):
        events = positive_raw_events()
        events[2]["process"]["entity_id"] = "PROC-999"
        events[2]["process"]["pid"] = 4100
        events[2]["process"]["name"] = "admin-console.exe"
        self.assertEqual(len(evaluate_detection(prepare_all(events))), 0)

    def test_wrong_group_no_match(self):
        events = positive_raw_events()
        events[0]["group"]["name"] = "Standard-Users"
        self.assertEqual(len(evaluate_detection(prepare_all(events))), 0)

    def test_t06_and_t07_exact_ten_minutes_vs_plus_one_second(self):
        exact_cands = evaluate_detection(prepare_all(positive_raw_events("2026-12-01T09:10:00Z")), timedelta(minutes=10))
        self.assertEqual(len(exact_cands), 1)

        late_cands = evaluate_detection(prepare_all(positive_raw_events("2026-12-01T09:10:01Z")), timedelta(minutes=10))
        self.assertEqual(len(late_cands), 0)

    def test_network_before_process_ordering_no_match(self):
        events = [
            make_ident("E-ID", "2026-12-01T09:00:00Z"),
            make_net("E-NE", "2026-12-01T09:02:00Z"),
            make_proc("E-PR", "2026-12-01T09:04:00Z"),
        ]
        self.assertEqual(len(evaluate_detection(prepare_all(events))), 0)

    def test_t08_t09_and_incomplete_record_quarantined(self):
        bad_net = make_net("BAD-NET", "2026-12-01T09:05:00Z")
        del bad_net["process"]["entity_id"]
        with tempfile.TemporaryDirectory() as tmp:
            jsonl_path = Path(tmp) / "test_events.jsonl"
            jsonl_path.write_text(
                "\n".join([
                    "not-json-at-all",
                    json.dumps(make_ident("NAIVE-1", "2026-12-01T09:00:00")),
                    json.dumps(make_ident("DUP-1", "2026-12-01T09:01:00Z")),
                    json.dumps(make_ident("DUP-1", "2026-12-01T09:01:30Z")),
                    json.dumps(bad_net),
                    json.dumps(make_ident("VALID-1", "2026-12-01T09:02:00Z")),
                ]) + "\n",
                encoding="utf-8",
            )
            valid, invalid = load_jsonl(jsonl_path)
            self.assertEqual([r["event_id"] for r in valid], ["DUP-1", "VALID-1"])
            self.assertEqual(len(invalid), 4)

    def test_t10_late_ingestion_matches_by_event_time(self):
        events = positive_raw_events(net_time="2026-12-01T09:08:00Z", net_ingestion="2026-12-01T09:45:00Z")
        cands = evaluate_detection(prepare_all(events), timedelta(minutes=10))
        self.assertEqual(len(cands), 1)


    def test_benign_maintenance_sequence_remains_not_determined(self):
        events = positive_raw_events("2026-12-01T09:04:00Z", "2026-12-01T09:04:03Z")
        cands = evaluate_detection(prepare_all(events))
        self.assertEqual(len(cands), 1)
        self.assertEqual(cands[0]["conclusion"], "NOT_DETERMINED")


if __name__ == "__main__":
    unittest.main()
