import argparse
import json
from pathlib import Path
from typing import Any


REQUIRED_BASELINE_CHECKS = [
    "defender_antivirus_enabled",
    "defender_realtime_protection_enabled",
    "firewall_domain_enabled",
    "firewall_private_enabled",
    "firewall_public_enabled",
    "uac_enable_lua",
    "uac_secure_desktop",
]


def load_json(path_str: str) -> dict[str, Any]:
    path = Path(path_str)
    if not path.is_file():
        raise FileNotFoundError(f"JSON file not found: {path}")
    with path.open("r", encoding="utf-8-sig") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"Expected top-level JSON object in {path}")
    return data


def check_boolean(
    observation_wrapper: dict[str, Any],
    expected: bool,
    control_name: str,
    evidence_ref: str,
    review_on_passive: bool = False,
    running_mode: str | None = None,
) -> dict[str, Any]:
    if not isinstance(expected, bool):
        raise ValueError(f"Expected boolean for {control_name}, got {type(expected).__name__}")

    status_flag = observation_wrapper.get("collection_status")
    if status_flag != "success":
        return {
            "control": control_name,
            "status": "UNKNOWN",
            "expected": expected,
            "observed": None,
            "evidence": evidence_ref,
            "reason": f"Collection status was '{status_flag}'; control state could not be verified.",
        }

    if "value" not in observation_wrapper or not isinstance(observation_wrapper["value"], bool):
        return {
            "control": control_name,
            "status": "UNKNOWN",
            "expected": expected,
            "observed": observation_wrapper.get("value"),
            "evidence": evidence_ref,
            "reason": "Observed boolean value is missing or malformed.",
        }

    observed = observation_wrapper["value"]
    if review_on_passive and running_mode and running_mode.lower() == "passive" and observed != expected:
        return {
            "control": control_name,
            "status": "REVIEW",
            "expected": expected,
            "observed": observed,
            "running_mode": running_mode,
            "evidence": evidence_ref,
            "reason": "Defender is in Passive mode; confirm whether another approved antivirus provider is active.",
        }

    return {
        "control": control_name,
        "status": "PASS" if observed == expected else "FAIL",
        "expected": expected,
        "observed": observed,
        "evidence": evidence_ref,
        "reason": (
            "Observed boolean matches baseline expectation."
            if observed == expected
            else "Observed boolean differs from learning baseline expectation."
        ),
    }


def check_int_setting(
    raw_value: Any,
    expected: int,
    control_name: str,
    evidence_ref: str,
    collection_status: str = "success",
) -> dict[str, Any]:
    if isinstance(expected, bool) or not isinstance(expected, int):
        raise ValueError(f"Expected integer for {control_name}")

    if collection_status != "success":
        return {
            "control": control_name,
            "status": "UNKNOWN",
            "expected": expected,
            "observed": None,
            "evidence": evidence_ref,
            "reason": f"Collection status was '{collection_status}'; setting could not be read.",
        }

    if isinstance(raw_value, bool) or not isinstance(raw_value, int):
        return {
            "control": control_name,
            "status": "UNKNOWN",
            "expected": expected,
            "observed": raw_value,
            "evidence": evidence_ref,
            "reason": "Observed integer setting is missing or non-integer.",
        }

    return {
        "control": control_name,
        "status": "PASS" if raw_value == expected else "FAIL",
        "expected": expected,
        "observed": raw_value,
        "evidence": evidence_ref,
        "reason": (
            "Observed setting matches baseline expectation."
            if raw_value == expected
            else "Observed setting differs from learning baseline expectation."
        ),
    }


def validate_inputs(observation: dict[str, Any], baseline: dict[str, Any]) -> None:
    for key in ["schema_version", "collected_at_utc", "asset", "controls"]:
        if key not in observation:
            raise KeyError(f"Missing required observation key: {key}")
    if not isinstance(observation["controls"], dict):
        raise ValueError("Observation 'controls' must be an object")

    checks = baseline.get("checks")
    if not isinstance(checks, dict):
        raise ValueError("Baseline 'checks' must be an object")
    for req in REQUIRED_BASELINE_CHECKS:
        if req not in checks:
            raise KeyError(f"Missing required baseline check key: {req}")


def assess(observation: dict[str, Any], baseline: dict[str, Any]) -> dict[str, Any]:
    validate_inputs(observation, baseline)

    checks_cfg = baseline["checks"]
    controls = observation["controls"]
    defender = controls.get("defender", {})
    defender_status = defender.get("collection_status", "error") if isinstance(defender, dict) else "error"
    running_mode = defender.get("running_mode") if isinstance(defender, dict) else None

    findings: list[dict[str, Any]] = []

    findings.append(
        check_boolean(
            {
                "collection_status": defender_status,
                "value": defender.get("antivirus_enabled") if isinstance(defender, dict) else None,
            },
            checks_cfg["defender_antivirus_enabled"],
            "Microsoft Defender Antivirus Enabled",
            "controls.defender.antivirus_enabled",
            review_on_passive=True,
            running_mode=running_mode,
        )
    )

    findings.append(
        check_boolean(
            {
                "collection_status": defender_status,
                "value": defender.get("real_time_protection_enabled") if isinstance(defender, dict) else None,
            },
            checks_cfg["defender_realtime_protection_enabled"],
            "Microsoft Defender Real-Time Protection Enabled",
            "controls.defender.real_time_protection_enabled",
            review_on_passive=True,
            running_mode=running_mode,
        )
    )

    profiles_raw = controls.get("firewall_profiles")
    profile_map: dict[str, dict[str, Any]] = {}
    firewall_collection_ok = isinstance(profiles_raw, list)
    if firewall_collection_ok:
        for item in profiles_raw:
            if isinstance(item, dict) and "name" in item:
                profile_map[str(item["name"]).lower()] = item

    profile_checks = [
        ("domain", "firewall_domain_enabled", "Windows Firewall Domain Profile Enabled"),
        ("private", "firewall_private_enabled", "Windows Firewall Private Profile Enabled"),
        ("public", "firewall_public_enabled", "Windows Firewall Public Profile Enabled"),
    ]

    for prof_key, baseline_key, label in profile_checks:
        if not firewall_collection_ok:
            findings.append(
                {
                    "control": label,
                    "status": "UNKNOWN",
                    "expected": checks_cfg[baseline_key],
                    "observed": None,
                    "evidence": f"controls.firewall_profiles[{prof_key}]",
                    "reason": "Firewall profile list was not collected as an array.",
                }
            )
        elif prof_key not in profile_map or "enabled" not in profile_map[prof_key]:
            findings.append(
                {
                    "control": label,
                    "status": "UNKNOWN",
                    "expected": checks_cfg[baseline_key],
                    "observed": None,
                    "evidence": f"controls.firewall_profiles[{prof_key}]",
                    "reason": f"Firewall profile '{prof_key}' not found in collected data.",
                }
            )
        else:
            findings.append(
                check_boolean(
                    {
                        "collection_status": "success",
                        "value": profile_map[prof_key]["enabled"],
                    },
                    checks_cfg[baseline_key],
                    label,
                    f"controls.firewall_profiles.{prof_key}.enabled",
                )
            )

    uac = controls.get("uac", {})
    uac_status = uac.get("collection_status", "error") if isinstance(uac, dict) else "error"

    findings.append(
        check_int_setting(
            uac.get("enable_lua") if isinstance(uac, dict) else None,
            checks_cfg["uac_enable_lua"],
            "UAC EnableLUA",
            "controls.uac.enable_lua",
            collection_status=uac_status,
        )
    )

    findings.append(
        check_int_setting(
            uac.get("prompt_on_secure_desktop") if isinstance(uac, dict) else None,
            checks_cfg["uac_secure_desktop"],
            "UAC PromptOnSecureDesktop",
            "controls.uac.prompt_on_secure_desktop",
            collection_status=uac_status,
        )
    )

    summary = {"PASS": 0, "FAIL": 0, "REVIEW": 0, "UNKNOWN": 0}
    for finding in findings:
        state = finding["status"]
        summary[state] = summary.get(state, 0) + 1

    combined_limitations = list(observation.get("limitations", []))
    for item in baseline.get("limitations", []):
        if item not in combined_limitations:
            combined_limitations.append(item)
    combined_limitations.append(
        "This assessment engine expects all required baseline keys in the input baseline file."
    )

    return {
        "assessment_schema_version": "1.0",
        "collected_at_utc": observation["collected_at_utc"],
        "baseline_id": baseline.get("baseline_id", "unknown"),
        "baseline_version": baseline.get("version", "unknown"),
        "asset": observation.get("asset", {}),
        "summary": summary,
        "findings": findings,
        "limitations": combined_limitations,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Assess selected Windows endpoint settings."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    try:
        observation = load_json(args.input)
        baseline = load_json(args.baseline)
        report = assess(observation, baseline)
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8-sig") as file:
            json.dump(report, file, indent=2)
        print("Assessment completed.")
        print(f"Output: {output_path}")
        print(json.dumps(report["summary"], indent=2))
    except (OSError, json.JSONDecodeError, ValueError, KeyError) as error:
        print(f"Assessment failed: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
