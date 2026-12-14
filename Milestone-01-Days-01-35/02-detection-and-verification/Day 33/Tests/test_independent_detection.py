import copy
import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from src.day33.independent_detection import (
    evaluate_independent,
    load_independent_jsonl,
    prepare_independent_record,
)


def base_chain(net_time="2026-12-02T08:06:00Z", net_ing="2026-12-02T08:06:02Z"):
    return [
        {
            "event_id": "IND-T1",
            "source": "SYNTHETIC_IAM",
            "event_type": "identity.sensitive_group_added",
            "event_time": "2026-12-02T11:00:00+03:00",
            "ingestion_time": "2026-12-02T08:00:02Z",
            "host": {"asset_id": "WKS-T1", "name": "wks-t1"},
            "user": {"id": "usr-t1"},
            "group": {"name": "Tier1-Admins"},
        },
        {
            "event_id": "PROC-T1",
            "source": "SYNTHETIC_EDR",
            "event_type": "process.started",
            "event_time": "2026-12-02T08:02:00Z",
            "ingestion_time": "2026-12-02T08:02:01Z",
            "host": {"asset_id": "WKS-T1", "name": "wks-t1"},
            "user": {"id": "usr-t1"},
            "process": {"entity_id": "ent-t1", "pid": 5001, "name": "admin-tool.exe"},
        },
        {
            "event_id": "NET-T1",
            "source": "SYNTHETIC_NET",
            "event_type": "network.connection",
            "event_time": net_time,
            "ingestion_time": net_ing,
            "host": {"asset_id": "WKS-T1", "name": "wks-t1"},
            "user": {"id": "usr-t1"},
            "process": {"entity_id": "ent-t1", "pid": 5001, "name": "admin-tool.exe"},
            "network": {"destination": {"ip": "198.51.100.55", "port": 443}},
        },
    ]


def prep_list(ev_list):
    return [prepare_independent_record(ev, idx + 1) for idx, ev in enumerate(ev_list)]


class TestIndependentDetection(unittest.TestCase):
    def test_positive_match_and_non_mutation(self):
        raw = base_chain()
        raw_snapshot = copy.deepcopy(raw)
        cands = evaluate_independent(prep_list(raw))
        self.assertEqual(raw, raw_snapshot)
        self.assertEqual(len(cands), 1)
        self.assertEqual(cands[0]["conclusion"], "NOT_DETERMINED")
        self.assertEqual(cands[0]["source_event_ids"], ["IND-T1", "PROC-T1", "NET-T1"])

    def test_lookalike_same_pid_and_name_different_entity_no_match(self):
        ev = base_chain()
        ev[2]["process"]["entity_id"] = "ent-other"
        self.assertEqual(len(evaluate_independent(prep_list(ev))), 0)

    def test_exact_ten_minute_boundary_vs_plus_one_second(self):
        ok_cands = evaluate_independent(prep_list(base_chain("2026-12-02T08:10:00Z")), timedelta(minutes=10))
        self.assertEqual(len(ok_cands), 1)
        late_cands = evaluate_independent(prep_list(base_chain("2026-12-02T08:10:01Z")), timedelta(minutes=10))
        self.assertEqual(len(late_cands), 0)

    def test_out_of_order_and_late_ingestion_still_match_by_event_time(self):
        ev = base_chain(net_time="2026-12-02T08:08:00Z", net_ing="2026-12-02T09:30:00Z")
        reversed_ev = list(reversed(ev))
        cands = evaluate_independent(prep_list(reversed_ev), timedelta(minutes=10))
        self.assertEqual(len(cands), 1)
        self.assertEqual(cands[0]["network_ingestion_lag_seconds"], 4920.0)

    def test_malformed_duplicate_incomplete_and_naive_timestamp_quarantined(self):
        bad_net = base_chain()[2]
        del bad_net["process"]["entity_id"]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "events.jsonl"
            p.write_text(
                "\n".join([
                    "{bad json",
                    json.dumps(base_chain()[0]),
                    json.dumps(base_chain()[0]),
                    json.dumps(bad_net),
                    json.dumps({**base_chain()[0], "event_id": "NAIVE-1", "event_time": "2026-12-02T08:00:00"}),
                ]) + "\n",
                encoding="utf-8",
            )
            valid, quarantined = load_independent_jsonl(p)
            self.assertEqual(len(valid), 1)
            self.assertEqual(len(quarantined), 4)


if __name__ == "__main__":
    unittest.main()
