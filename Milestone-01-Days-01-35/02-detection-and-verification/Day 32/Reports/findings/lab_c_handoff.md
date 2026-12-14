# SOC Investigation Handoff

## 1. Case information
Case ID: `CASE-032-LABC`
Alert ID: `ALT-20261205-0088` (`Outbound TLS Connection After Scripted Helper Execution`)
Analyst: Junior SOC Analyst (Triage Review & Escalation Handoff)
Investigation time: `2026-12-05T14:36:07.094363Z`
Scope: Host `NS-WKS-208` (`ASSET-208`), Account `fin.ops2` (`USER-208`), Alert event `2026-12-05T09:12:06Z` (ingested `2026-12-05T09:12:11Z`)

## 2. Investigative question

What sequence of identity, process, DNS, endpoint connection, and network-flow events occurred around `2026-12-05T09:12:06Z` on `NS-WKS-208` (`fin.ops2`), how defensible are the links, and does the evidence support a routine scheduled finance sync or warrant senior-analyst escalation?

## 3. Evidence sources

| Source | Available? | Coverage | Limitations |
|---|---|---|---|
| `identity_simulator` | Yes | Interactive user logon (`AUTH-308-001`) | Session context only; does not prove individual child process launch |
| `endpoint_simulator` | Yes | Process starts (`PROC-308-001`, `PROC-308-002`) and connection (`CONN-308-003`) | Duplicate `PROC-308-002` quarantined; synthetic entity IDs |
| `dns_sensor_simulator` | Yes | A-record lookup (`DNS-308-001`, `+03:00` converted to `09:12:04Z`) | Shared/dynamic IP answers and DNS caching can affect precision |
| `network_sensor_simulator` | Yes | Outbound TCP/443 flow (`FLOW-308-001`) | Lacks `host.asset_id` and `process`; ingested ~12.4 min late |
| `sensor_health_simulator` | Yes | Heartbeat for `NS-FLOW-CORE-02` (`HB-308-001`) | Point-in-time status; does not prove zero drops across entire window |

## 4. Timeline

| UTC time | Event ID | Source | Observation | Correlation |
|---|---|---|---|---|
| `2026-12-05T09:00:00Z` | `AUTH-308-001` | `identity_simulator` | user_logon | `CORR-032-004, CORR-032-005, CORR-032-006` |
| `2026-12-05T09:12:00Z` | `PROC-308-001` | `endpoint_simulator` | process_start | `CORR-032-001, CORR-032-005` |
| `2026-12-05T09:12:02Z` | `PROC-308-002` | `endpoint_simulator` | process_start | `CORR-032-001, CORR-032-006` |
| `2026-12-05T09:12:04Z` | `DNS-308-001` | `dns_sensor_simulator` | dns_answer (sync.fin.example.test) | `CORR-032-003` |
| `2026-12-05T09:12:06Z` | `CONN-308-003` | `endpoint_simulator` | endpoint_network_connection (198.51.100.140:443) | `CORR-032-002, CORR-032-004` |
| `2026-12-05T09:12:07Z` | `FLOW-308-001` | `network_sensor_simulator` | network_flow (198.51.100.140:443) | `CORR-032-002, CORR-032-003, CORR-032-007` |
| `2026-12-05T09:12:10Z` | `HB-308-001` | `sensor_health_simulator` | sensor_heartbeat | `CORR-032-007` |

## 5. Correlation findings

| Linked records | Matching fields | Match type | Uncertainty |
|---|---|---|---|
| `PROC-308-001` -> `PROC-308-002` (parent_process_entity_to_child_process) | `process.entity_id == process.parent_entity_id` | `exact_synthetic_entity_reference` | relies on synthetic process entity linkage (dt=2.0s, win=10.0s) |
| `CONN-308-003` -> `FLOW-308-001` (endpoint_connection_matches_network_flow) | `source_ip, source_port, destination_ip, destination_port, protocol` | `exact_tuple_and_bounded_time` | network record does not identify the process; source host attribution is based on IP mapping; clock accuracy has not been independently verified (dt=1.0s, win=10.0s) |
| `DNS-308-001` -> `FLOW-308-001` (dns_answer_matches_network_flow_destination) | `dns.answers, network.destination_ip` | `approximate_answer_and_bounded_time` | approximate link; shared IPs or DNS caching can mislead (dt=3.0s, win=10.0s) |
| `AUTH-308-001` -> `CONN-308-003` (earlier_user_logon_context_for_endpoint_event) | `host.asset_id, user.id` | `contextual_asset_user_and_preceding_time` | contextual session link only (dt=n/as, win=10.0s) |
| `AUTH-308-001` -> `PROC-308-001` (earlier_user_logon_context_for_endpoint_event) | `host.asset_id, user.id` | `contextual_asset_user_and_preceding_time` | contextual session link only (dt=n/as, win=10.0s) |
| `AUTH-308-001` -> `PROC-308-002` (earlier_user_logon_context_for_endpoint_event) | `host.asset_id, user.id` | `contextual_asset_user_and_preceding_time` | contextual session link only (dt=n/as, win=10.0s) |
| `HB-308-001` -> `FLOW-308-001` (sensor_heartbeat_shares_sensor_id) | `sensor_id` | `exact_synthetic_sensor_reference` | single heartbeat does not prove uninterrupted collection (dt=n/as, win=10.0s) |

## 6. Competing explanations

### Hypothesis A
Routine scheduled/user-initiated finance sync: `fin.ops2` logged on (`09:00:00Z`), `finance-scheduler.exe` spawned `ledger-sync-helper.exe` (`09:12:02Z`), resolved `sync.fin.example.test` (`198.51.100.140`, `09:12:04Z`), and opened HTTPS/443 (`09:12:06Z` / flow `09:12:07Z`).
Supporting evidence: Aligned timestamps (`09:12:00Z` to `09:12:07Z`), matching 5-tuple (`192.0.2.208:54812` -> `198.51.100.140:443`), matching DNS answer (`198.51.100.140`), and `fin.ops2` session context.
Contradicting evidence: None directly contradicting the sequence in the synthetic records, though network flow arrived with a ~12-minute ingestion delay (`09:24:30Z`).
Missing evidence: No code signature, binary hash, allowlist/change-ticket record, or TLS/payload inspection confirming `sync.fin.example.test` is an approved finance destination.

### Hypothesis B
Scripted/helper-driven unauthorised outbound connection or masqueraded/compromised helper tool using a finance-like naming pattern to reach `198.51.100.140:443`.
Supporting evidence: Alert `ALT-20261205-0088` flagged an outbound TLS connection following scripted helper execution; `FLOW-308-001` lacks host/process fields and was delayed in ingestion.
Contradicting evidence: DNS query (`sync.fin.example.test`) and process names align with a finance sync job under `fin.ops2`.
Missing evidence: Full parent/grandparent command line, binary signer/hash provenance, proxy/TLS SNI logs, and verification of `fin.ops2` activity.

## 7. Evidence gaps

- Network flow FLOW-308-001 lacks host.asset_id; host attribution relies on IP/timing context
- Quarantined records: 1 (duplicate `PROC-308-002` detected and isolated).
- No binary hash, code-signing status, proxy/TLS SNI log, or change/job schedule confirmation is present in the evidence package.

## 8. Findings

What is directly observed: `AUTH-308-001` (`09:00:00Z`), `PROC-308-001` (`09:12:00Z`), `PROC-308-002` (`09:12:02Z`, normalised from `+03:00` / `Z`), `DNS-308-001` (`09:12:04Z` from `12:12:04+03:00`), `CONN-308-003` (`09:12:06Z`), `FLOW-308-001` (`09:12:07Z`, ingested `09:24:30Z`), and `HB-308-001` (`09:12:10Z`) across `dns_sensor_simulator, endpoint_simulator, identity_simulator, network_sensor_simulator, sensor_health_simulator`.
What is inferred: `CONN-308-003` and `FLOW-308-001` likely represent the same TCP/443 flow based on matching 5-tuple and a 1.0s timestamp difference, and `DNS-308-001` aligns in time/IP with `198.51.100.140`.
What remains unknown: Whether `ledger-sync-helper.exe` and `198.51.100.140` are authorised finance tooling or unauthorised/abusive activity (`NOT_DETERMINED` / pending senior review).

## 9. Confidence and limitations

Confidence in timeline ordering and exact 5-tuple/entity linkage is moderate for the synthetic fixture, but overall incident confidence is bounded because all data is synthetic training telemetry, `FLOW-308-001` lacks native `host.asset_id` and `process` attribution, ingestion delays exist, and binary/proxy context is absent.

## 10. Recommended next steps

- Continue investigation and pull process command-line/hash/signer telemetry, proxy or TLS SNI logs for `198.51.100.140:443`, and finance job/change records for `fin.ops2`.
- Do not perform unauthorized host containment or account/network changes; follow SOC escalation procedures.

## 11. Escalation / handoff

Recommend **Escalate to a senior analyst (with continued triage)** for case `CASE-032-LABC` / alert `ALT-20261205-0088` because outbound TLS activity from a spawned helper lacks binary/destination verification and the network flow record arrived with delayed ingestion and no direct asset/process tag.
