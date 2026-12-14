import tempfile
import unittest
from pathlib import Path
from src.day32.correlate_events import correlate_records
from tests.day32._helpers import pipeline_from_lines


class TestCorrelation(unittest.TestCase):
    def test_different_source_port_not_same_connection_and_dns_client_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = {"schema_version":"1.0","source":"ep_sim","event_id":"C-EP-1","event_type":"endpoint_network_connection","event_time":"2026-12-03T10:00:00Z","host":{"asset_id":"A-2","hostname":"H-2"},"user":{"id":"U-2","name":"u2"},"process":{"entity_id":"P-2","pid":5111,"name":"client.exe"},"network":{"source_ip":"198.51.100.50","source_port":60001,"destination_ip":"203.0.113.99","destination_port":8443,"protocol":"tcp"},"provenance":{"record_origin":"synthetic"}}
            fl = {"schema_version":"1.0","source":"net_sim","event_id":"C-FL-1","event_type":"network_flow","event_time":"2026-12-03T10:00:02Z","host":{"asset_id":None,"hostname":None},"user":None,"process":None,"network":{"source_ip":"198.51.100.50","source_port":60002,"destination_ip":"203.0.113.99","destination_port":8443,"protocol":"tcp","sensor_id":"S-9"},"provenance":{"record_origin":"synthetic"}}
            dns_other_client = {"schema_version":"1.0","source":"dns_sim","event_id":"C-DNS-1","event_type":"dns_answer","event_time":"2026-12-03T10:00:01Z","host":{"asset_id":"A-3","hostname":"H-3"},"user":None,"dns":{"query":"api.example.test","record_type":"A","answers":["203.0.113.99"]},"network":{"client_ip":"198.51.100.88","resolver_ip":"198.51.100.53"},"provenance":{"record_origin":"synthetic"}}
            norm, _ = pipeline_from_lines(Path(tmp), "corr.jsonl", [ep, fl, dns_other_client])
            corrs = correlate_records(norm, time_window_seconds=10.0)
            tuple_matches = [c for c in corrs if c["relationship"] == "endpoint_connection_matches_network_flow"]
            self.assertEqual(len(tuple_matches), 0)
            dns_matches = [c for c in corrs if c["relationship"] == "dns_answer_matches_network_flow_destination"]
            self.assertEqual(len(dns_matches), 1)
            self.assertFalse(dns_matches[0]["same_client_ip"])


if __name__ == "__main__":
    unittest.main()
