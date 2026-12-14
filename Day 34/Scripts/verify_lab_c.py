from pathlib import Path
import sys

def main() -> int:
    repo = Path(r"C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity")
    targets = [
        repo / "docs" / "day34" / "lab-c" / "triage-and-prioritisation.md",
        repo / "docs" / "day34" / "lab-c" / "operations-and-comms.md",
        repo / "reports" / "day34" / "lab-c" / "escalation-ns-case-034-001.md",
    ]

    required_snippets = [
        "NS-CASE-034-001",
        "MR-CASE-034-B",
        "KEEP_OPEN_INCONCLUSIVE",
        "CHG-MR-2026-017",
        "unverified_verbal_note",
        "degraded_visibility",
        "6140",
        "MR-D34-EV-005",
        "bundle-017.pkg",
    ]

    for p in targets:
        assert p.exists(), f"Missing file: {p}"
        raw = p.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), f"Unexpected UTF-8 BOM in {p}"
        text = raw.decode("utf-8")
        assert len(text.strip()) > 0, f"Empty file: {p}"

    combined = "\n".join(p.read_text(encoding="utf-8") for p in targets)
    missing = [s for s in required_snippets if s not in combined]
    if missing:
        print("Missing required terms:", missing)
        return 1

    print(f"Verified {len(targets)} Lab C files cleanly with all {len(required_snippets)} required terms.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
