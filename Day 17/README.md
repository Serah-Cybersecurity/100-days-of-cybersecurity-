# Day 17 - Network Control & Boundary Defence

**Author:** Serah Mulwa

## Overview

Day 17 covers DHCP (DORA), ARP and neighbor states, routing tables and default gateways, NAT/PAT, stateful vs. stateless firewalls, ACL rule ordering, host firewall inspection (`Get-NetFirewallProfile`, `pfirewall.log`, `ufw`, `nftables`), Wireshark ARP/ICMP/DHCP packet inspection, and Python firewall log triage.

---

## 1. Hands-On Artifacts & CARL Summaries

### A. Python Firewall Log Triage & Investigation Report
* **Artifacts:** `scripts/firewall_triage.py`, `lab/data/sample_firewall_events.csv`, `reports/firewall-investigation.md`
* **Scoping Note:** `firewall_triage.py` is a standard-library Python firewall log triage script tested on synthetic CSV logs (`sample_firewall_events.csv`). Repeated `DENY`/`DROP` blocks are investigative leads that still need rule IDs, NAT context, and endpoint/identity telemetry to interpret fully.
* **CARL Summary:** Manual review of firewall allow/deny logs slows initial triage when spotting repeated blocked connection patterns. I wrote `firewall_triage.py` using Python's standard library to validate 10-column CSV rows, IP addresses, protocols, actions, and ports (`0`–`65535`), count verdicts, and flag repeated `DENY`/`DROP` patterns (`>= 3` records) on synthetic data, then documented `INV-2026-1103-01` (`3` inbound `TCP/3389` blocks from `203.0.113.50` to `192.0.2.10` and a blocked outbound `TCP/445` attempt). This reinforced separating confirmed facts from interpretations and documenting missing rule IDs, NAT mappings, and endpoint/identity telemetry.

### B. ARP, Routing, Wireshark & Host Firewall Labs
* **Artifacts:** `notes/arp-routing-investigation.md`, `notes/wireshark-packet-analysis.md`, `notes/firewall-inspection.md`, `notes/network-inventory.md`, `screenshots/`
* **CARL Summary:** Verifying how local frames cross a boundary and how host firewalls log traffic requires direct observation rather than relying on theory alone. I inspected `ip route` and `ip neigh` (`10.0.2.2` transitioning from `STALE` to `REACHABLE` after a ping), filtered ARP/ICMP/DHCP traffic in Wireshark on `enp0s3`, and inspected Windows Firewall profiles/`pfirewall.log` (after elevating privileges) alongside Linux `ufw` and `nftables`. This strengthened my ability to verify baseline states, permissions, and evidence boundaries before making changes.

---

## 2. Core Theory & Supporting Training

* **Core Reference Notes:** `notes/core-networking-theory.md` and `notes/firewall-fundamentals.md`.
* **Supporting Training:** Hands-on lab exercises with `ip`, `ping`, `ufw`, `nftables`, PowerShell firewall cmdlets, Wireshark, and networking fundamentals.

---

## 3. Scope & Limitations

* **Synthetic & Lab Environment:** Triage runs were performed on synthetic CSV data and local lab VMs rather than live production traffic.
* **Missing Context:** Firewall verdicts alone lack rule IDs, full NAT translation state, and endpoint process or user/identity telemetry.