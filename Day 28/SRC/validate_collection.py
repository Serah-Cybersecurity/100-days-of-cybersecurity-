import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ALLOWED_STATUSES = {"SUCCESS", "NO_DATA", "ERROR"}

REQUIRED_ROOT_FIELDS = {
    "schema_version",
    "collector_version",
    "collection_id",
    "collected_at_utc",
    "computer_name",
    "powershell_version",
    "sections",
}

REQUIRED_SECTION_FIELDS = {
    "section",
    "status",
    "collected_at_utc",
    "item_count",
    "data",
    "error",
}


def is_utc_timestamp(value):
    if not isinstance(value, str) or not value:
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    if parsed.tzinfo is None:
        return False
    offset = parsed.utcoffset()
    return offset == timezone.utc.utcoffset(parsed)


def validate_collection(collection):
    errors = []

    if not isinstance(collection, dict):
        return ["Root value must be a JSON object."]

    missing = REQUIRED_ROOT_FIELDS - collection.keys()
    if missing:
        errors.append(f"Missing root fields: {sorted(missing)}")

    if "collected_at_utc" in collection:
        if not is_utc_timestamp(collection["collected_at_utc"]):
            errors.append("Root collected_at_utc must be timezone-aware UTC.")

    sections = collection.get("sections")
    if not isinstance(sections, list):
        errors.append("sections must be a list.")
        return errors

    seen_names = set()
    for index, section in enumerate(sections):
        if not isinstance(section, dict):
            errors.append(f"Section {index} must be a JSON object.")
            continue

        missing_section = REQUIRED_SECTION_FIELDS - section.keys()
        if missing_section:
            errors.append(
                f"Section {index} missing fields: {sorted(missing_section)}"
            )
            continue

        name = section["section"]
        if not isinstance(name, str) or not name.strip():
            errors.append(f"Section {index} has an invalid name.")
        elif name in seen_names:
            errors.append(f"Duplicate section name: {name}")
        else:
            seen_names.add(name)

        if section["status"] not in ALLOWED_STATUSES:
            errors.append(f"Section {index} has an invalid status.")

        if not is_utc_timestamp(section["collected_at_utc"]):
            errors.append(f"Section {index} has an invalid UTC timestamp.")

        count = section["item_count"]
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            errors.append(
                f"Section {index} item_count must be a non-negative integer."
            )

        if not isinstance(section["data"], list):
            errors.append(f"Section {index} data must be a list.")
        elif isinstance(count, int) and not isinstance(count, bool):
            if count != len(section["data"]):
                errors.append(
                    f"Section {index} item_count does not match data length."
                )

        if section["status"] == "ERROR":
            if not isinstance(section["error"], str) or not section["error"]:
                errors.append(
                    f"Section {index} ERROR status needs an error message."
                )

        if section["status"] == "SUCCESS" and count == 0:
            errors.append(
                f"Section {index} SUCCESS status cannot have zero items."
            )

        if section["status"] == "NO_DATA" and count != 0:
            errors.append(
                f"Section {index} NO_DATA status must have zero items."
            )

    return errors


def main():
    parser = argparse.ArgumentParser(
        description="Validate a Day 28 endpoint collection JSON file."
    )
    parser.add_argument("collection_file", type=Path)
    args = parser.parse_args()

    if not args.collection_file.is_file():
        print("ERROR: Collection file does not exist.")
        return 2

    try:
        with args.collection_file.open("r", encoding="utf-8-sig") as file:
            collection = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        print(f"ERROR: Could not read valid JSON: {error}")
        return 2

    errors = validate_collection(collection)
    if errors:
        print("VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print("VALIDATION PASSED")
    print(f"Collection ID: {collection['collection_id']}")
    print(f"Sections: {len(collection['sections'])}")
    for section in collection["sections"]:
        print(
            f"{section['section']}: "
            f"{section['status']} "
            f"({section['item_count']} items)"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())