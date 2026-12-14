VALID_CODES = {
    "D01": "EDR architecture",
    "D02": "Telemetry quality",
    "D03": "Timestamp handling",
    "D04": "Entity resolution",
    "D05": "Investigation reasoning",
    "D06": "Detection engineering",
    "D07": "SOC case management",
    "D08": "Python engineering",
    "D09": "Test interpretation",
    "D10": "Cross-platform reasoning",
    "D11": "Evidence quality",
    "D12": "Professional judgement",
}

VALID_MASTERY_STATES = (
    "Not corrected",
    "Partially corrected",
    "Corrected with guidance",
    "Demonstrated independently",
    "Independently demonstrated and verified",
)


def build_finding(
    item_id: str,
    code: str,
    error_detail: str,
    prerequisite: str,
    mastery_state: str,
    retest_passed: bool = False,
) -> dict:
    if code not in VALID_CODES:
        raise ValueError(f"Unknown diagnostic code: {code}")
    if mastery_state not in VALID_MASTERY_STATES:
        raise ValueError(f"Invalid mastery state: {mastery_state}")
    if mastery_state == "Independently demonstrated and verified" and not retest_passed:
        raise ValueError(
            "Cannot mark 'Independently demonstrated and verified' without a passed independent retest"
        )

    return {
        "item_id": item_id,
        "code": code,
        "area": VALID_CODES[code],
        "error_detail": error_detail,
        "prerequisite": prerequisite,
        "mastery_state": mastery_state,
        "retest_passed": bool(retest_passed),
    }


def summarize_section_scores(scores: dict) -> dict:
    # scores maps section_letter -> (earned, max_marks)
    total_earned = 0
    total_max = 0
    for sec, pair in scores.items():
        earned, max_marks = pair
        if earned < 0 or max_marks <= 0 or earned > max_marks:
            raise ValueError(f"Invalid score pair for section {sec}: {pair}")
        total_earned += earned
        total_max += max_marks

    return {
        "total_earned": total_earned,
        "total_max": total_max,
        "percentage": round((total_earned / total_max) * 100, 2),
    }


if __name__ == "__main__":
    sample_scores = {
        "A": (10, 10), "B": (10, 10), "C": (10, 10), "D": (15, 15), "E": (15, 15),
        "F": (15, 15), "G": (10, 10), "H": (5, 5), "I": (5, 5), "J": (5, 5),
    }
    print("Sample Summary:", summarize_section_scores(sample_scores))
    finding = build_finding(
        item_id="C-01",
        code="D03",
        error_detail="Converted +03:00 to UTC and rejected naive timestamp without offset",
        prerequisite="Distinguishing offset-aware timestamps from timezone-naive strings",
        mastery_state="Independently demonstrated and verified",
        retest_passed=True,
    )
    print("Verified Finding:", finding)
