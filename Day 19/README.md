# Day 19: Network Threat Hunting & Log Analysis with Zeek

**Author:** Serah Mulwa  
**Lab Date:** November 5, 2026 (INV-2026-DAY19-001)

## Overview

Hands-on lab covering packet capture on Parrot OS (	cpdump, capinfos, Wireshark), Zeek (9.0.1) protocol logging (conn.log, dns.log, ssl.log, packet_filter.log), cross-log correlation via session uids (jq and grep -F), custom event-driven Zeek scripting (scripts/watch_dns.zeek), and a standard-library Python log summary script (scripts/zeek_log_summary.py).

## Hands-On Artifacts & Proofs

- `scripts/watch_dns.zeek` — Custom Zeek event handler hooking `dns_request` to print `example.com` query details (originator, resolver, query, `qtype`) during replay.
- `scripts/zeek_log_summary.py` — Standard-library Python script (`json`, `collections.Counter`, `pathlib`) summarizing newline-delimited JSON Zeek logs and tracking malformed/non-dict records.
- `reports/network-monitoring-investigation.md` — Investigation report (INV-2026-DAY19-001) documenting lab setup, observations, unknowns, and scope limits.
- `pcap/day19.pcap` — Captured lab traffic file used for offline inspection and Zeek analysis.

## Technical Notes

- `notes/conn-log-analysis.md`
- `notes/dns-analysis.md`
- `notes/dns-telemetry-and-frequency-analysis.md`
- `notes/event-correlation.md`
- `notes/event-correlation-and-uid-pivoting.md`
- `notes/Event-Driven-Network-Detection.md`
- `notes/http-tls-analysis.md`
- `notes/packet-capture-lab.md`
- `notes/suricata-vs-zeek.md`
- `notes/technical-setup.md`
- `notes/threat-hunting-and-baselining.md`
- `notes/tls-and-http-metadata-inspection.md`
- `notes/zeek-architecture.md`
- `notes/zeek-internal-pipeline.md`
- `notes/zeek-log-analyser.md`
- `notes/zeek-processing.md`

## Screenshots

- `screenshots/adding-official-zeek-repo.png`
- `screenshots/apt-dependency-conflict.png`
- `screenshots/apt-pinning-configuration.png`
- `screenshots/apt-update-retry.png`
- `screenshots/custom-zeek-script-execution.png`
- `screenshots/dns-error-filtering-query.png`
- `screenshots/dns-frequency-count-pipeline.png`
- `screenshots/dns-log-tsv-transform.png`
- `screenshots/docker-output-files-listing.png`
- `screenshots/docker-volume-mount-execution.png`
- `screenshots/docker-volume-path-error.png`
- `screenshots/docker-zeek-pull-and-verify.png`
- `screenshots/event-correlation-uid-pivot.png`
- `screenshots/inspecting-conn-log.png`
- `screenshots/inspecting-dns-json-log.png`
- `screenshots/inspecting-dns-log.png`
- `screenshots/jq-conn-log-head.png`
- `screenshots/jq-json-connection-parsing.png`
- `screenshots/launching-wireshark-cli.png`
- `screenshots/project-directory-setup.png`
- `screenshots/ssl-log-dissection-and-tsv.png`
- `screenshots/successful-zeek-installation.png`
- `screenshots/system-environment-inspection.png`
- `screenshots/validating-docker-logs.png`
- `screenshots/wireshark-dns-filter-query.png`
- `screenshots/wireshark-dns-response-inspection.png`
- `screenshots/wireshark-tls-filter-sni.png`
- `screenshots/zeek-apt-policy-check.png`
- `screenshots/zeek-docker-execution-success.png`
- `screenshots/zeek-generated-logs-listing.png`
- `screenshots/zeek-output-directory-files.png`
- `screenshots/zeek-path-and-initial-run.png`

## Scope, Limitations & Supporting Training

- **Scope & Limitations:** Executed in a local virtualized lab environment on controlled DNS/HTTPS test traffic (example.com) rather than live enterprise production networks. Network metadata and event summaries do not establish malicious intent on their own; encrypted traffic (such as TLS payloads or Encrypted Client Hello / DoH / DoT) limits passive clear-text visibility, and endpoint/host context is required to identify local processes.
- **Supporting Training:** Structured coursework and self-paced cybersecurity study notes support these lab exercises; headline claims are anchored to verified scripts, captures, and notes rather than course badges alone.
