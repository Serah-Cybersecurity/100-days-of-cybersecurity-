# Day 16 - DNS Security, Investigation & Heuristic Triage

## Overview

Day 16 covers DNS resolution hierarchy, record types, caching/TTL, response codes (`NOERROR` vs. `NODATA`, `NXDOMAIN`, `SERVFAIL`, `REFUSED`), DNSSEC vs. DoT/DoH trade-offs, client-first troubleshooting (`dig`, `nslookup`, `Resolve-DnsName`, `/etc/resolv.conf`), Wireshark DNS filtering, and a standard-library Python CLI heuristic analyzer (`scripts/dns_analyzer.py`).

All testing in this module used synthetic JSONL telemetry (`lab/data/dns-events.jsonl`, 17 records across 3 clients) and lab captures (`dns-sample.pcapng`) in a virtualized Parrot OS environment. `dns_analyzer.py` is a heuristic triage/learning utility—not a production detection or SOAR engine.

---

## 1. Hands-On Artifacts & CARL Summaries

### A. Python Heuristic DNS Analyzer (`scripts/dns_analyzer.py`)
* **Context:** Reviewing raw DNS log lines manually or relying on a single noisy indicator makes it easy to miss bursty behavior or drown in false positives.
* **Action:** Built `dns_analyzer.py` using Python's standard library (`argparse`, `ipaddress`, `json`, `sys`, `collections`, `datetime`, `pathlib`) to normalize timezone-aware timestamps to UTC, validate client IPs and RFC 1035 domain/label lengths (253 max total, 63 max per label), compute rolling-window peak query counts and `TXT`/`NXDOMAIN` metrics, flag clients meeting at least two indicators (`[REVIEW REQUIRED]`), and handle missing files (exit code `2`) and empty/malformed inputs (exit code `1` with line warnings).
* **Result:** Verified across 7 test cases in `reports/test-results.md`, including threshold tuning (`--min-queries 9`, `--long-name 80`), missing file handling, and malformed JSON (`tests/malformed.jsonl`).

### B. DNS Investigation & Triage Report (`reports/dns-investigation-report.md`)
* **Context:** Flagging an anomalous client in a synthetic log only helps an investigation if you separate behavioral signals from confirmed malicious activity and state missing telemetry.
* **Action:** Analyzed 17 synthetic DNS records across `192.0.2.10`, `192.0.2.25`, and `192.0.2.30` querying resolver `192.0.2.53` (Case `DAY16-DNS-001`), alongside `dig` (`+noall +answer`, `+dnssec`, `+stats`) and Wireshark DNS filter checks (`dns-sample.pcapng`).
* **Result:** Identified `192.0.2.25` as a review candidate (8 queries, 65-character `application-health-check-...` names, 6 `TXT` queries / 75%, peak 8 in window) while noting that automated health checks/monitoring can resemble these patterns and require endpoint or resolver correlation to confirm intent.

---

## 2. Repository Structure

* `scripts/dns_analyzer.py` - Standard-library Python CLI heuristic DNS analyzer.
* `lab/data/dns-events.jsonl` - 17-record synthetic DNS event dataset.
* `tests/malformed.jsonl` - Malformed JSON negative test fixture.
* `reports/dns-investigation-report.md` - Case `DAY16-DNS-001` investigation report.
* `reports/test-results.md` - 7-test validation log for `dns_analyzer.py`.
* `notes/` - DNS architecture, records, caching/RCODEs, DNSSEC/DoH/DoT, tunneling, and troubleshooting guides (`notes/_archive/` holds superseded drafts).
* `screenshots/` - `dig`, Wireshark, resolver, and CLI test screenshots.

---

## 3. Supporting Training & Limitations

* **Supporting Training:** Built on hands-on lab practice with `dig`, `nslookup`, Wireshark, Linux/Windows resolver checks, and networking/security study exercises (kept as supporting study rather than production claims).
* **Key Limitations:** Heuristic thresholds do not prove DNS tunneling, C2, or exfiltration on their own; encrypted DNS (DoH/DoT) can reduce perimeter visibility; and endpoint process/resolver logs are required for full attribution.