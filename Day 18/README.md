# Day 18: Network Security Monitoring & Suricata Lab

**Author:** Serah Mulwa  
**Lab Date:** November 4, 2026 (INV-20261104-DNS-01)

## Overview

Hands-on lab covering Network Security Monitoring (NSM) concepts, DNS packet capture and inspection (	cpdump, dig, Wireshark), custom Suricata rule validation (suricata -T), offline PCAP replay (suricata -r against `pcap/dns-example.pcap`), `jq` inspection, a standard-library Python EVE summary script (`src/eve_summary.py`), and an investigation report (`reports/network-monitoring-investigation.md`).

## Key Artifacts

- `rules/local.rules` — Custom local rule (`sid:1000001`) matching `example.com` in `dns.query` (
ocase).
- `src/eve_summary.py` — Standard-library Python parser (`json`, `collections.Counter`, `pathlib`) summarizing newline-delimited EVE JSON events, alerts, severities, and malformed lines.
- `reports/network-monitoring-investigation.md` — Lab investigation report documenting observed facts (8 packets / 936 bytes in capture; 17 EVE records and 4 alerts in the summarized run), unknowns, and detection limitations.

## Notes on Disk

- `notes/alert-triage.md`
- `notes/detection-engineering.md`
- `notes/eve-analyzer.md`
- `notes/eve-json-telemetry.md`
- `notes/ns-capture-lab.md`
- `notes/nsm-architecture.md`
- `notes/offline-analysis.md`
- `notes/pcap-analysis.md`
- `notes/suricata-rules.md`
- `notes/suricata-rules-and-custom-signature.md`
- `notes/suricata-usage-rules.md`

## Screenshots on Disk

- `screenshots/custom-rule-alert-generation-fast-log.png`
- `screenshots/custom-rule-configuration.png`
- `screenshots/dig-dns-queries-generation.png`
- `screenshots/environment-setup-and-audit.png`
- `screenshots/interface-identification-and-tcpdump-start.png`
- `screenshots/jq-eve-json-alert-matching.png`
- `screenshots/jq-eve-json-dns-events-filter.png`
- `screenshots/python-eve-summary-script-execution.png`
- `screenshots/screenshot-2026-11-04-210243.png`
- `screenshots/suricata-config-test-and-rules-dir.png`
- `screenshots/suricata-config-test-successful.png`
- `screenshots/suricata-custom-rule-syntax-test-passed.png`
- `screenshots/suricata-environment-setup.png`
- `screenshots/suricata-installation.png`
- `screenshots/suricata-offline-output-directory-and-logs.png`
- `screenshots/suricata-offline-pcap-replay.png`
- `screenshots/suricata-offline-replay-and-jq-custom-fields.png`
- `screenshots/suricata-output-logs-eve-json.png`
- `screenshots/tcpdump-pcap-capture-verification.png`
- `screenshots/wireshark-display-filter-dns-queries.png`
- `screenshots/wireshark-dns-packet-overview.png`
- `screenshots/wireshark-packet-details-and-transaction-id.png`

## Scope & Limitations

- Executed in a local lab environment using controlled DNS traffic (`example.com`) rather than live enterprise production traffic.
- A signature match or `eve_summary.py` count summarizes logged events; it does not prove malicious intent on its own or replace multi-source correlation, host/EDR telemetry, or encrypted DNS (DoH/DoT) visibility.
