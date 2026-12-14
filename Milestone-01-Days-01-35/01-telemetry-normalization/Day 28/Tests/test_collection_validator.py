import unittest

from src.day28.validate_collection import (
    is_utc_timestamp,
    validate_collection,
)


def make_valid_collection():
    return {
        "schema_version": "1.0",
        "collector_version": "1.0.0",
        "collection_id": "TRAINING-COLLECTION-001",
        "collected_at_utc": "2026-11-29T10:00:00Z",
        "computer_name": "TRAINING-WKS-01",
        "powershell_version": "5.1",
        "sections": [
            {
                "section": "operating_system",
                "status": "SUCCESS",
                "collected_at_utc": "2026-11-29T10:00:01Z",
                "item_count": 1,
                "data": [{"caption": "Synthetic Windows"}],
                "error": None,
            },
            {
                "section": "security_events",
                "status": "NO_DATA",
                "collected_at_utc": "2026-11-29T10:00:02Z",
                "item_count": 0,
                "data": [],
                "error": None,
            },
        ],
    }


class TestCollectionValidator(unittest.TestCase):
    def test_valid_collection(self):
        self.assertEqual(
            validate_collection(make_valid_collection()),
            [],
        )

    def test_reject_naive_timestamp(self):
        self.assertFalse(
            is_utc_timestamp("2026-11-29T10:00:00")
        )

    def test_reject_non_utc_timestamp(self):
        self.assertFalse(
            is_utc_timestamp("2026-11-29T13:00:00+03:00")
        )

    def test_reject_missing_root_field(self):
        collection = make_valid_collection()
        del collection["computer_name"]
        errors = validate_collection(collection)
        self.assertTrue(
            any("Missing root fields" in error for error in errors)
        )

    def test_reject_unknown_status(self):
        collection = make_valid_collection()
        collection["sections"][0]["status"] = "MAYBE"
        errors = validate_collection(collection)
        self.assertTrue(
            any("invalid status" in error for error in errors)
        )

    def test_reject_count_mismatch(self):
        collection = make_valid_collection()
        collection["sections"][0]["item_count"] = 5
        errors = validate_collection(collection)
        self.assertTrue(
            any("does not match data length" in error for error in errors)
        )

    def test_reject_error_without_message(self):
        collection = make_valid_collection()
        collection["sections"][0]["status"] = "ERROR"
        collection["sections"][0]["error"] = None
        errors = validate_collection(collection)
        self.assertTrue(
            any("needs an error message" in error for error in errors)
        )


if __name__ == "__main__":
    unittest.main()