def assess_case(case: dict) -> dict:
    # Separate impact (potential/observed consequence) from confidence (evidence strength)
    impact = case.get("impact", "unknown")
    confidence = case.get("confidence", "unknown")
    has_confirmed_compromise = bool(case.get("confirmed_unauthorized_impact", False))
    has_verified_approval = bool(case.get("verified_change_approval", False))

    if has_confirmed_compromise:
        classification = "security_incident"
        disposition = "confirmed_incident"
    elif has_verified_approval and not case.get("anomalous_context", False):
        classification = "normal_or_expected_event"
        disposition = "benign_or_expected"
    else:
        classification = "suspicious_activity_under_review"
        disposition = "inconclusive_escalate" if impact in {"high", "critical"} else "requires_additional_investigation"

    return {
        "alert_id": case.get("alert_id"),
        "classification": classification,
        "impact": impact,
        "confidence": confidence,
        "disposition": disposition,
    }


def main() -> None:
    sample_cases = [
        {
            "alert_id": "ALT-NS-3401",
            "impact": "high",
            "confidence": "low",
            "verified_change_approval": False,
            "anomalous_context": True,
            "confirmed_unauthorized_impact": False,
        },
        {
            "alert_id": "ALT-NS-3402",
            "impact": "low",
            "confidence": "high",
            "verified_change_approval": True,
            "anomalous_context": False,
            "confirmed_unauthorized_impact": False,
        },
        {
            "alert_id": "ALT-NS-3403",
            "impact": "high",
            "confidence": "high",
            "verified_change_approval": False,
            "anomalous_context": True,
            "confirmed_unauthorized_impact": True,
        },
    ]

    for item in sample_cases:
        print(assess_case(item))


if __name__ == "__main__":
    main()
