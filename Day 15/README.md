# Day 15 - Network Traffic Analysis, TShark Automation & Forensic Reporting

## Executive Overview

Day 15 of my Cybersecurity Journey covers offline network traffic analysis (NTA), packet encapsulation and protocol mechanics, Wireshark and TShark filtering, a standard-library Python CLI metadata utility (\scripts/pcap_summary.py\), and an evidence-bounded investigation report (\eports/packet-analysis-report.md\).

All lab testing in this module was conducted on sample capture files (\http_redirects.pcapng\ and local lab exercises) in a virtualized Parrot OS environment. \pcap_summary.py\ is a learning and SOC triage CLI utility—not a production SOAR integration.

---

## 1. Hands-On Artifacts & CARL Summaries

### A. Python CLI Metadata Utility (\scripts/pcap_summary.py\)
* **Context:** Reviewing packet captures manually or via ad-hoc shell strings is slow and error-prone when summarizing protocol counts, endpoints, and communication pairs.
* **Action:** Built \pcap_summary.py\ using Python's standard library (\rgparse\, \csv\, \io\, \shutil.which\, \subprocess.run\ with explicit argument lists and \shell=False\, \collections.Counter\, and \pathlib.Path\) to extract metadata without inspecting application payloads, while returning exit code \1\ on empty results and exit code \2\ on missing or invalid inputs.
* **Result:** Verified clean compilation, normal execution on \http_redirects.pcapng\ (271 packets), and graceful error handling on missing files and \	ests/invalid-capture.txt\.

### B. Packet Capture Triage & Forensic Report (\eports/packet-analysis-report.md\)
* **Context:** Raw packet counts and filter hits only become useful in a SOC when paired with integrity baselines, protocol/session context, and clear scope boundaries.
* **Action:** Baselined \http_redirects.pcapng\ with SHA-256 (\f432a6b71d06cd20720f7763e584014edd0a43c3b55981c682d1b7640207abc\) and \capinfos\ (271 packets, 47 kB file / 38 kB data), inspected Wireshark Protocol Hierarchy, Endpoints (\127.0.0.1\), and TCP Conversations (48 streams to port 80), and tested filters including \	cp\, \http\, \dns\, \icmp\, \rp\, \	cp.analysis.retransmission\, and \http.response.code == 302\.
* **Result:** Documented an objective local loopback baseline with zero retransmissions and zero 302 redirects, while explicitly noting that wire captures alone do not show local process IDs, user accounts, or encrypted payloads.

---

## 2. Validation Summary

| Check | Objective | Expected Outcome | Status |
| :--- | :--- | :--- | :--- |
| **1** | Python Runtime | Python 3.11+ available | Verified |
| **2** | Syntax Check | Clean bytecode compilation | Verified |
| **3** | TShark Discovery | \shutil.which("tshark")\ resolves binary | Verified |
| **4** | Capture Header Check | \capinfos\ confirms 271 packets on \http_redirects.pcapng\ | Verified |
| **5** | Hash Baseline | SHA-256 recorded and unchanged post-run | Verified |
| **6** | CLI Execution | Prints packet total, bytes, protocols, endpoints, and top pairs | Verified |
| **7** | Missing File | Missing \.pcapng\ caught cleanly with exit code \2\ | Verified |
| **8** | Invalid Capture | \	ests/invalid-capture.txt\ caught cleanly with exit code \2\ | Verified |

---

## 3. Repository Structure

* \scripts/pcap_summary.py\ - Standard-library Python CLI tool wrapping TShark metadata extraction.
* \eports/packet-analysis-report.md\ - Case \DAY15-NTA-001\ offline PCAP analysis report.
* \	ests/invalid-capture.txt\ - Negative test input for invalid capture handling.
* \
otes/\ - Protocol, Wireshark filtering, capture management, validation, and SIEM correlation notes.
* \screenshots/\ - Terminal and Wireshark verification captures.

---

## 4. Supporting Training & Self-Audit Notes

* **Supporting Training:** Concepts in this module build on hands-on practice with Wireshark, TShark, \capinfos\, Linux CLI/networking fundamentals, and guided SOC/networking lab exercises (treated as supporting study rather than production credentials).
* **Key Limitations:** Packet headers/metadata do not establish malicious intent on their own, local host logs (such as Sysmon/EDR/auth logs) are needed for process and user attribution, and TLS/DoH limits cleartext payload and query visibility.