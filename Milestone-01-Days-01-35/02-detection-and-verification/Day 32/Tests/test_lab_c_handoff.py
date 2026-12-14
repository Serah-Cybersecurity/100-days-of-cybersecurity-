import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestLabCHandoff(unittest.TestCase):
    def test_lab_c_handoff_generates_all_eleven_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_md = Path(tmp) / "lab_c_handoff.md"
            res = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "src.day32.lab_c_handoff",
                    "--input-dir",
                    "data/training/day32/lab_c",
                    "--output-path",
                    str(out_md),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Alert valid: True", res.stdout)
            text = out_md.read_text(encoding="utf-8")
            for heading in [
                "## 1. Case information",
                "## 2. Investigative question",
                "## 3. Evidence sources",
                "## 4. Timeline",
                "## 5. Correlation findings",
                "## 6. Competing explanations",
                "## 7. Evidence gaps",
                "## 8. Findings",
                "## 9. Confidence and limitations",
                "## 10. Recommended next steps",
                "## 11. Escalation / handoff",
            ]:
                self.assertIn(heading, text)


if __name__ == "__main__":
    unittest.main()
