from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REQUIRED_ROOT_KEYS = {
    "schema_version",
    "dataset_id",
    "synthetic",
    "snapshot_time_utc",
    "domain",
    "users",
    "groups",
}


class DatasetValidationError(ValueError):
    """Raised when a directory snapshot fails structural or schema validation."""


def load_dataset(path: str | Path) -> dict[str, Any]:
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Snapshot file not found: {target}")
    raw_text = target.read_text(encoding="utf-8-sig")
    parsed = json.loads(raw_text)
    if not isinstance(parsed, dict):
        raise DatasetValidationError("Snapshot root must be a JSON object.")
    return parsed


def validate_dataset(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if not isinstance(data, dict):
        return ["Dataset root must be a dictionary."]

    missing_keys = sorted(REQUIRED_ROOT_KEYS - set(data.keys()))
    if missing_keys:
        errors.append(f"Missing required root keys: {', '.join(missing_keys)}")

    if data.get("synthetic") is not True:
        errors.append("Root field 'synthetic' must strictly be True.")

    users = data.get("users")
    groups = data.get("groups")

    if not isinstance(users, list):
        errors.append("Field 'users' must be a list.")
        users = []

    if not isinstance(groups, list):
        errors.append("Field 'groups' must be a list.")
        groups = []

    for idx, user in enumerate(users):
        if not isinstance(user, dict):
            errors.append(f"User at index {idx} must be an object.")
            continue

        obj_id = user.get("object_id")
        if not isinstance(obj_id, str) or not obj_id.strip():
            errors.append(f"User at index {idx} must have a non-empty string 'object_id'.")

        upn = user.get("upn")
        if not isinstance(upn, str) or not upn.strip():
            errors.append(f"User at index {idx} must have a non-empty string 'upn'.")

        enabled = user.get("enabled")
        if not isinstance(enabled, bool):
            errors.append(f"User at index {idx} must have a boolean 'enabled' field.")

    for g_idx, group in enumerate(groups):
        if not isinstance(group, dict):
            errors.append(f"Group at index {g_idx} must be an object.")
            continue

        members = group.get("members")
        if not isinstance(members, list):
            errors.append(f"Group at index {g_idx} ('{group.get('group_id', 'unknown')}') 'members' must be a list.")
            continue

        for m_idx, member in enumerate(members):
            if not isinstance(member, str) or not member.strip():
                errors.append(
                    f"Group at index {g_idx} member at index {m_idx} must be a non-empty string ID."
                )

    return errors


def analyse_dataset(data: dict[str, Any]) -> dict[str, Any]:
    validation_errors = validate_dataset(data)
    if validation_errors:
        raise DatasetValidationError("; ".join(validation_errors))

    users: list[dict[str, Any]] = data["users"]
    groups: list[dict[str, Any]] = data["groups"]

    id_counts = Counter(u["object_id"].strip() for u in users)
    duplicate_ids = sorted(oid for oid, count in id_counts.items() if count > 1)

    user_by_id: dict[str, dict[str, Any]] = {}
    for u in users:
        oid = u["object_id"].strip()
        if oid not in user_by_id:
            user_by_id[oid] = u

    upn_counts = Counter(u["upn"].strip().lower() for u in users)
    duplicate_upns = sorted(upn for upn, count in upn_counts.items() if count > 1)

    findings: list[dict[str, Any]] = []

    for oid in duplicate_ids:
        matching_users = [
            {"object_id": u["object_id"], "account_name": u.get("account_name", ""), "enabled": u["enabled"]}
            for u in users
            if u["object_id"].strip() == oid
        ]
        findings.append({
            "finding_type": "DUPLICATE_OBJECT_ID",
            "category": "data_quality",
            "object_id": oid,
            "affected_users": matching_users,
            "detail": f"User object_id '{oid}' appears {len(matching_users)} times in the snapshot.",
        })

    for upn in duplicate_upns:
        matching_users = [
            {"object_id": u["object_id"], "account_name": u.get("account_name", ""), "enabled": u["enabled"]}
            for u in users
            if u["upn"].strip().lower() == upn
        ]
        findings.append({
            "finding_type": "DUPLICATE_UPN",
            "category": "data_quality",
            "upn": upn,
            "affected_users": matching_users,
            "detail": f"UPN '{upn}' is shared across {len(matching_users)} accounts in the snapshot.",
        })

    for group in groups:
        group_id = group.get("group_id", "")
        group_name = group.get("name", "")
        is_privileged = bool(group.get("privileged", False))
        members: list[str] = group["members"]

        for member_id in members:
            clean_member = member_id.strip()
            if clean_member not in user_by_id:
                findings.append({
                    "finding_type": "UNKNOWN_MEMBER_REFERENCE",
                    "category": "data_quality",
                    "group_id": group_id,
                    "group_name": group_name,
                    "member_id": clean_member,
                    "detail": f"Member ID '{clean_member}' in group '{group_name}' ({group_id}) does not match any user object_id.",
                })
            else:
                user_rec = user_by_id[clean_member]
                if is_privileged and user_rec["enabled"] is False:
                    findings.append({
                        "finding_type": "DISABLED_USER_IN_PRIVILEGED_GROUP",
                        "category": "access_governance",
                        "group_id": group_id,
                        "group_name": group_name,
                        "object_id": clean_member,
                        "account_name": user_rec.get("account_name", ""),
                        "detail": f"Disabled user '{user_rec.get('account_name', '')}' ({clean_member}) is listed in privileged group '{group_name}' ({group_id}).",
                    })

    return {
        "schema_version": data["schema_version"],
        "dataset_id": data["dataset_id"],
        "synthetic": True,
        "domain": data["domain"],
        "snapshot_time_utc": data["snapshot_time_utc"],
        "user_count": len(users),
        "group_count": len(groups),
        "finding_count": len(findings),
        "findings": findings,
        "analysis_note": (
            "Synthetic training analysis only. Findings represent directory data-quality and "
            "access-governance review items requiring contextual investigation; they do not prove compromise."
        ),
    }


def render_markdown_report(report: dict[str, Any]) -> str:
    lines = [
        f"# Directory Analysis Report - {report['dataset_id']}",
        "",
        f"- **Domain:** `{report['domain']}`",
        f"- **Snapshot Time (UTC):** `{report['snapshot_time_utc']}`",
        f"- **Synthetic:** `{report['synthetic']}`",
        f"- **Users / Groups:** {report['user_count']} users, {report['group_count']} groups",
        f"- **Findings Count:** {report['finding_count']}",
        "",
        "## Findings",
    ]
    if not report["findings"]:
        lines.append("- No findings detected.")
    else:
        for item in report["findings"]:
            lines.append(f"- **{item['finding_type']}** (`{item['category']}`): {item['detail']}")
    lines.extend([
        "",
        "## Scope Note",
        report["analysis_note"],
    ])
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and analyse a synthetic Day 29 directory snapshot.")
    parser.add_argument("input_path", help="Path to directory snapshot JSON")
    parser.add_argument("--output", dest="output_path", help="Optional output JSON report path")
    parser.add_argument("--markdown-output", dest="markdown_path", help="Optional output Markdown summary path")
    args = parser.parse_args(argv)

    try:
        raw_data = load_dataset(args.input_path)
        report = analyse_dataset(raw_data)
    except (OSError, json.JSONDecodeError, DatasetValidationError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    rendered = json.dumps(report, indent=2)
    if args.output_path:
        out_file = Path(args.output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote findings report to {out_file} ({report['finding_count']} findings).")
    else:
        print(rendered)

    if args.markdown_path:
        md_file = Path(args.markdown_path)
        md_file.parent.mkdir(parents=True, exist_ok=True)
        md_file.write_text(render_markdown_report(report), encoding="utf-8")
        print(f"Wrote markdown summary to {md_file}.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
