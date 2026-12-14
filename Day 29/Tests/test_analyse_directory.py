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


def make_valid_payload() -> dict:
    return {
        "schema_version": "1.0",
        "dataset_id": "NORTHSTAR-TRAINING-029",
        "synthetic": True,
        "snapshot_time_utc": "2026-11-30T08:00:00Z",
        "domain": "northstar.example",
        "users": [
            {
                "object_id": "U001",
                "account_name": "j.smith",
                "upn": "j.smith@northstar.example",
                "enabled": True,
            },
            {
                "object_id": "U002",
                "account_name": "a.lee",
                "upn": "a.lee@northstar.example",
                "enabled": True,
            },
        ],
        "groups": [
            {
                "group_id": "G001",
                "name": "Admins",
                "privileged": True,
                "members": ["U002"],
            }
        ],
    }


class TestDirectoryAnalysis(unittest.TestCase):
    def test_snapshot_file_loads_and_detects_expected_findings(self):
        snapshot = load_dataset(REPO_ROOT / "data/training/day29/directory_snapshot.json")
        report = analyse_dataset(snapshot)
        types = [f["finding_type"] for f in report["findings"]]
        self.assertIn("DUPLICATE_UPN", types)
        self.assertIn("UNKNOWN_MEMBER_REFERENCE", types)
        self.assertIn("DISABLED_USER_IN_PRIVILEGED_GROUP", types)
        self.assertIn("do not prove compromise", report["analysis_note"])

    def test_rejects_non_synthetic_flag(self):
        payload = make_valid_payload()
        payload["synthetic"] = False
        errors = validate_dataset(payload)
        self.assertTrue(len(errors) > 0)
        with self.assertRaises(DatasetValidationError):
            analyse_dataset(payload)

    def test_rejects_missing_root_keys(self):
        payload = make_valid_payload()
        del payload["domain"]
        self.assertTrue(len(validate_dataset(payload)) > 0)

    def test_rejects_non_list_users_or_groups(self):
        payload = make_valid_payload()
        payload["users"] = "not-a-list"
        self.assertTrue(len(validate_dataset(payload)) > 0)

        payload2 = make_valid_payload()
        payload2["groups"] = {"group_id": "G001"}
        self.assertTrue(len(validate_dataset(payload2)) > 0)

    def test_rejects_duplicate_or_empty_user_object_id(self):
        payload = make_valid_payload()
        payload["users"][1]["object_id"] = "U001"
        report = analyse_dataset(payload)
        self.assertTrue(any(f["finding_type"] == "DUPLICATE_OBJECT_ID" for f in report["findings"]))

        payload2 = copy.deepcopy(make_valid_payload())
        payload2["users"][0]["object_id"] = ""
        self.assertTrue(len(validate_dataset(payload2)) > 0)

    def test_rejects_non_boolean_enabled_or_invalid_upn(self):
        payload = make_valid_payload()
        payload["users"][0]["enabled"] = "true"
        self.assertTrue(len(validate_dataset(payload)) > 0)

        payload2 = copy.deepcopy(make_valid_payload())
        payload2["users"][0]["upn"] = 123
        self.assertTrue(len(validate_dataset(payload2)) > 0)

    def test_rejects_non_list_group_members_or_non_string_member_id(self):
        payload = make_valid_payload()
        payload["groups"][0]["members"] = "U002"
        self.assertTrue(len(validate_dataset(payload)) > 0)

        payload2 = copy.deepcopy(make_valid_payload())
        payload2["groups"][0]["members"] = [42]
        self.assertTrue(len(validate_dataset(payload2)) > 0)


if __name__ == "__main__":
    unittest.main()
