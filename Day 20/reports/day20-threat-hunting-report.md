# Day 20: Integrated Threat Hunting Report

## Objective
Correlate Suricata EVE JSON logs with Zeek network logs using Community ID flow hashes.

## Findings
- **PCAP File:** `day20.pcap`
- **Community ID:** `1:qQZURsTvBl7+lXx5x83z0/kKpQA=`
- **Matched Traffic:** DNS query and response sessions to `example.com`.
- **Correlation Status:** Successfully mapped Suricata EVE alerts to corresponding session records in Zeek.
