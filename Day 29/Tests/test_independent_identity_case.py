import copy
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.day29.analyse_directory import (
    DatasetValidationError,
    analyse_dataset,
    load_dataset,
    validate_dataset,
)


def build_base_case() -> dict:
    return {
        "schema_version": "1.0",
        "dataset_id": "NORTHSTAR-IND-029",
        "synthetic": True,
        "snapshot_time_utc": "2026-11-30T14:30:00Z",
        "domain": "northstar-services.example",
        "users": [
            {
                "object_id": "U101",
                "account_name": "d.okonkwo",
                "upn": "d.okonkwo@northstar-services.example",
                "enabled": True,
                "department": "Finance",
            },
            {
                "object_id": "U102",
                "account_name": "h.lindholm",
                "upn": "h.lindholm@northstar-services.example",
                "enabled": True,
                "department": "IT",
            },
            {
                "object_id": "U103",
                "account_name": "c.benitez",
                "upn": "c.benitez@northstar-services.example",
                "enabled": False,
                "department": "IT",
            },
        ],
        "groups": [
            {
                "group_id": "GRP-PRIV-ADMIN",
                "name": "Admins",
                "privileged": True,
                "members": ["U102"],
            },
            {
                "group_id": "GRP-FIN-AUDIT",
                "name": "Finance-Read",
                "privileged": False,
                "members": ["U101"],
            },
        ],
    }


class TestIndependentIdentityCase(unittest.TestCase):
    def test_independent_case_file_and_expected_findings(self):
        data = load_dataset(REPO_ROOT / "data/training/day29/independent_identity_case.json")
        self.assertTrue(data["synthetic"])
        self.assertGreaterEqual(len(data["users"]), 8)
        self.assertGreaterEqual(len(data["groups"]), 4)
        report = analyse_dataset(data)
        finding_types = {item["finding_type"] for item in report["findings"]}
        self.assertIn("DUPLICATE_UPN", finding_types)
        self.assertIn("UNKNOWN_MEMBER_REFERENCE", finding_types)
        self.assertIn("DISABLED_USER_IN_PRIVILEGED_GROUP", finding_types)
        self.assertIn("do not prove compromise", report["analysis_note"])

    def test_rejects_missing_or_false_synthetic_flag(self):
        payload = build_base_case()
        payload["synthetic"] = False
        self.assertTrue(len(validate_dataset(payload)) > 0)
        with self.assertRaises(DatasetValidationError):
            analyse_dataset(payload)

    def test_detects_duplicate_object_id(self):
        payload = copy.deepcopy(build_base_case())
        payload["users"][1]["object_id"] = "U101"
        report = analyse_dataset(payload)
        dup_ids = [f for f in report["findings"] if f["finding_type"] == "DUPLICATE_OBJECT_ID"]
        self.assertEqual(len(dup_ids), 1)
        self.assertEqual(dup_ids[0]["object_id"], "U101")

    def test_detects_duplicate_upn_and_unknown_member(self):
        payload = copy.deepcopy(build_base_case())
        payload["users"][1]["upn"] = "d.okonkwo@northstar-services.example"
        payload["groups"][1]["members"].append("U999")
        report = analyse_dataset(payload)
        types = [f["finding_type"] for f in report["findings"]]
        self.assertIn("DUPLICATE_UPN", types)
        self.assertIn("UNKNOWN_MEMBER_REFERENCE", types)

    def test_detects_disabled_user_in_privileged_group(self):
        payload = copy.deepcopy(build_base_case())
        payload["groups"][0]["members"].append("U103")
        report = analyse_dataset(payload)
        priv_disabled = [
            f for f in report["findings"]
            if f["finding_type"] == "DISABLED_USER_IN_PRIVILEGED_GROUP"
        ]
        self.assertEqual(len(priv_disabled), 1)
        self.assertEqual(priv_disabled[0]["object_id"], "U103")

    def test_rejects_malformed_user_and_group_fields(self):
        payload = copy.deepcopy(build_base_case())
        payload["users"][0]["enabled"] = "yes"
        payload["groups"][0]["members"] = "U102"
        self.assertTrue(len(validate_dataset(payload)) > 0)


if __name__ == "__main__":
    unittest.main()
