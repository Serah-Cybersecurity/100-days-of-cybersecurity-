import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ENGINE_DIR = REPO_ROOT / "day-27" / "src" / "day27"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

import assess_posture  # noqa: E402


BASE_OBS = {
    "schema_version": "1.0",
    "collected_at_utc": "2026-11-27T19:00:00.0000000Z",
    "asset": {"label": "local-training-device"},
    "controls": {
        "defender": {
            "collection_status": "success",
            "antivirus_enabled": True,
            "real_time_protection_enabled": True,
            "running_mode": "Active",
        },
        "firewall_profiles": [
            {"name": "Domain", "enabled": True},
            {"name": "Private", "enabled": True},
            {"name": "Public", "enabled": True},
        ],
        "uac": {
            "collection_status": "success",
            "enable_lua": 1,
            "prompt_on_secure_desktop": 1,
        },
    },
    "limitations": ["Snapshot only."],
}

BASE_LINE = {
    "baseline_id": "day27-learning-baseline-v1",
    "version": "1.0",
    "checks": {
        "defender_antivirus_enabled": True,
        "defender_realtime_protection_enabled": True,
        "firewall_domain_enabled": True,
        "firewall_private_enabled": True,
        "firewall_public_enabled": True,
        "uac_enable_lua": 1,
        "uac_secure_desktop": 1,
    },
    "limitations": ["Learning baseline only."],
}


class TestDay27Assessment(unittest.TestCase):
    def test_all_pass(self) -> None:
        report = assess_posture.assess(BASE_OBS, BASE_LINE)
        self.assertEqual(report["summary"]["PASS"], 7)
        self.assertEqual(report["summary"]["FAIL"], 0)
        self.assertEqual(report["summary"]["REVIEW"], 0)
        self.assertEqual(report["summary"]["UNKNOWN"], 0)

    def test_boolean_fail_on_public_firewall(self) -> None:
        obs = {
            **BASE_OBS,
            "controls": {
                **BASE_OBS["controls"],
                "firewall_profiles": [
                    {"name": "Domain", "enabled": True},
                    {"name": "Private", "enabled": True},
                    {"name": "Public", "enabled": False},
                ],
            },
        }
        report = assess_posture.assess(obs, BASE_LINE)
        pub = [f for f in report["findings"] if f["control"] == "Windows Firewall Public Profile Enabled"][0]
        self.assertEqual(pub["status"], "FAIL")

    def test_passive_mode_yields_review(self) -> None:
        obs = {
            **BASE_OBS,
            "controls": {
                **BASE_OBS["controls"],
                "defender": {
                    "collection_status": "success",
                    "antivirus_enabled": False,
                    "real_time_protection_enabled": False,
                    "running_mode": "Passive",
                },
            },
        }
        report = assess_posture.assess(obs, BASE_LINE)
        av = [f for f in report["findings"] if f["control"] == "Microsoft Defender Antivirus Enabled"][0]
        self.assertEqual(av["status"], "REVIEW")

    def test_collection_error_yields_unknown(self) -> None:
        obs = {
            **BASE_OBS,
            "controls": {
                **BASE_OBS["controls"],
                "uac": {"collection_status": "error", "message": "Access denied"},
            },
        }
        report = assess_posture.assess(obs, BASE_LINE)
        lua = [f for f in report["findings"] if f["control"] == "UAC EnableLUA"][0]
        self.assertEqual(lua["status"], "UNKNOWN")

    def test_int_setting_mismatch_yields_fail(self) -> None:
        obs = {
            **BASE_OBS,
            "controls": {
                **BASE_OBS["controls"],
                "uac": {
                    "collection_status": "success",
                    "enable_lua": 1,
                    "prompt_on_secure_desktop": 0,
                },
            },
        }
        report = assess_posture.assess(obs, BASE_LINE)
        psd = [f for f in report["findings"] if f["control"] == "UAC PromptOnSecureDesktop"][0]
        self.assertEqual(psd["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
