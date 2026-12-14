# Evidence Limitations & Telemetry Reality

- **Synthetic Training Data:** All events, asset IDs (`ASSET-032`), hostnames (`NS-WKS-032`), accounts (`analyst.training`), synthetic process entity IDs, and RFC 5737 / RFC 6890 example IPs are non-production training data.
- **No Automated Verdict:** Conclusions remain `NOT_DETERMINED` when evidence is synthetic, incomplete, or consistent with both benign and unauthorised activity.
- **Host & Network Reality Checks:** On Windows, Sysmon or Security log presence and `WinDefend` status do not automatically prove full endpoint telemetry coverage or enterprise EDR deployment. On Linux, PIDs can be reused over time, broad `grep` filters over `journalctl` are approximate, and missing/inactive `auditd` or unprivileged socket/journal views limit visibility.
- **Cross-Platform & Network Sensors:** macOS comparisons (Unified Logging and Apple's Endpoint Security framework) are conceptual when no macOS device is tested. Zeek (`uid`), Suricata EVE JSON (`flow_id`), and Wireshark captures reflect sensor vantage points and still require host/process/identity correlation.
