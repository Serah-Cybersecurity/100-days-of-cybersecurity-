import copy
import unittest

from src.day26.validate_case import CaseValidationError, parse_utc_timestamp, validate_case


def is_utc_timestamp(value, field_name="timestamp"):
    """Return True if value is a valid UTC ISO 8601 timestamp string, else False."""
    try:
        parse_utc_timestamp(value, field_name)
        return True
    except CaseValidationError:
        return False


VALID_CASE = {
    "case_id": "NS-2026-026",
    "title": "Synthetic Endpoint & Auth Triage Case NS-2026-026 on NS-WKS-014",
    "status": "Open",
    "priority": "P3",
    "created_at_utc": "2026-11-27T09:00:00Z",
    "updated_at_utc": "2026-11-27T09:05:00Z",
    "owner": "analyst01",
    "source": {
        "system": "Synthetic Endpoint Telemetry Feed",
        "alert_id": "ALT-NS-2026-026",
        "received_at_utc": "2026-11-27T09:00:30Z",
    },
    "summary": "Synthetic training case record for structured case validation and triage workflow practice.",
    "affected_assets": ["NS-WKS-014"],
    "entities": {
        "accounts": ["analyst01"],
        "logon_ids": ["0x4A1", "0x4A2"],
        "process_guids": ["{TRAINING-PROC-001}"],
        "ip_addresses": ["192.0.2.44", "203.0.113.20"],
    },
    "evidence": [
        {
            "evidence_id": "EV-026-001",
            "description": "Synthetic training endpoint event log sample for NS-2026-026",
            "path": "data/training/day25_endpoint_events.jsonl",
            "type": "jsonl_log",
            "is_original": True,
            "collected_at_utc": "2026-11-27T09:01:00Z",
            "limitations": "Synthetic training dataset with placeholder values.",
        }
    ],
    "observations": ["Initial observation."],
    "hypotheses": ["Initial hypothesis."],
    "findings": [],
    "decisions": ["Initial decision."],
    "next_actions": ["Run unit tests."],
    "escalation": {
        "required": False,
        "reason": "No confirmed unauthorized access in synthetic training record.",
    },
    "limitations": ["Synthetic training dataset only."],
}


class TestDay26CaseValidation(unittest.TestCase):
    def test_accepts_valid_case_and_utc_timestamps(self):
        case = copy.deepcopy(VALID_CASE)
        self.assertTrue(validate_case(case))
        self.assertTrue(is_utc_timestamp("2026-11-27T09:00:00Z"))
        self.assertTrue(is_utc_timestamp("2026-11-27T09:00:00+00:00"))

    def test_rejects_non_object_top_level(self):
        for bad_top in ([], "not-a-dict", True, 123, None):
            with self.subTest(bad_top=bad_top):
                with self.assertRaises(CaseValidationError):
                    validate_case(bad_top)

    def test_rejects_missing_required_field(self):
        case = copy.deepcopy(VALID_CASE)
        del case["owner"]
        with self.assertRaises(CaseValidationError):
            validate_case(case)

    def test_rejects_invalid_status_and_priority(self):
        case_bad_status = copy.deepcopy(VALID_CASE)
        case_bad_status["status"] = "BogusStatus"
        with self.assertRaises(CaseValidationError):
            validate_case(case_bad_status)

        case_bad_priority = copy.deepcopy(VALID_CASE)
        case_bad_priority["priority"] = "URGENT-ISH"
        with self.assertRaises(CaseValidationError):
            validate_case(case_bad_priority)

        case_bool_priority = copy.deepcopy(VALID_CASE)
        case_bool_priority["priority"] = True
        with self.assertRaises(CaseValidationError):
            validate_case(case_bool_priority)

    def test_rejects_naive_or_non_utc_timestamps(self):
        self.assertFalse(is_utc_timestamp("2026-11-27T09:00:00"))
        self.assertFalse(is_utc_timestamp("2026-11-27T09:00:00+03:00"))
        self.assertFalse(is_utc_timestamp("not-a-timestamp"))

        case = copy.deepcopy(VALID_CASE)
        case["created_at_utc"] = "2026-11-27T09:00:00"
        with self.assertRaises(CaseValidationError):
            validate_case(case)

    def test_rejects_non_boolean_where_boolean_expected(self):
        case_ev = copy.deepcopy(VALID_CASE)
        case_ev["evidence"][0]["is_original"] = "true"
        with self.assertRaises(CaseValidationError):
            validate_case(case_ev)

        case_esc = copy.deepcopy(VALID_CASE)
        case_esc["escalation"]["required"] = 0
        with self.assertRaises(CaseValidationError):
            validate_case(case_esc)

    def test_deepcopy_isolates_nested_mutation(self):
        case_mutated = copy.deepcopy(VALID_CASE)
        case_mutated["affected_assets"].append("NS-WKS-999")
        case_mutated["entities"]["accounts"].append("attacker_sim")

        self.assertEqual(VALID_CASE["affected_assets"], ["NS-WKS-014"])
        self.assertEqual(VALID_CASE["entities"]["accounts"], ["analyst01"])


if __name__ == "__main__":
    unittest.main()
