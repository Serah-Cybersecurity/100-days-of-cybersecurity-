# Lab B Independent Investigation Design & Correlation Defence

## 1. Scope & Ambiguities Tested
- **Endpoints & Users:** `NS-WKS-104` (`ASSET-104`, `192.0.2.104`, `ops.eng1` / `USER-104`) and `NS-WKS-109` (`ASSET-109`, `192.0.2.109`, `qa.runner` / `USER-109`).
- **Edge Cases Included:** `+02:00` non-UTC offset (`PROC-104-011`), delayed ingestion (`AUTH-104-001`, `PROC-104-011`, `FLOW-204-001`), out-of-order lines, duplicate `PROC-104-010`, malformed JSON line, missing `host.asset_id` and `process` on flow records, PID `5400` reuse across two hosts/processes, and shared destination IP `198.51.100.77:443`.
- **Stance:** `NOT_DETERMINED`.

## 2. Defence of Major Correlations

### A. Parent-to-Child Process (`PROC-104-010` -> `PROC-104-011`: `PENT-104-PARENT` -> `PENT-104-CHILD`)
1. **Why linked:** `PROC-104-011` (`artifact-uploader.exe`) specifies `parent_entity_id == "PENT-104-PARENT"`, matching `PROC-104-010` (`build-runner.exe`) on `ASSET-104`.
2. **Exact fields:** `process.entity_id`, `process.parent_entity_id`, `host.asset_id`, `event_time_utc`.
3. **Uniqueness:** Synthetic `entity_id` values are unique within this fixture, whereas `pid` alone is not (`pid: 5400` appears later on `ASSET-109`).
4. **Another entity:** Could describe another process if a simulator or spoofed log reused an entity ID or if two hosts shared non-unique synthetic IDs.
5. **Time window:** `10.0` seconds (`PROC-104-011` at `08:05:02Z` vs `PROC-104-010` at `08:05:00Z`, `2.0s` delta).
6. **Timestamp inaccuracies:** Clock skew, `+02:00` vs `Z` conversion mistakes, or delayed ingestion (`ingestion_time` at `08:19:10Z` for `PROC-104-011`).
7. **Alternative explanation:** A legitimate build/packaging wrapper (`build-runner.exe`) spawning `artifact-uploader.exe` during a normal engineering task.
8. **Evidence changing conclusion:** Verified parent-chain/command-line/hash telemetry from an authoritative endpoint sensor or evidence of process injection/masquerading.

### B. Endpoint Connection-to-Network Flow (`CONN-104-020` -> `FLOW-204-001` on `192.0.2.104:51201` -> `198.51.100.77:443`)
1. **Why linked:** Both records share the TCP 5-tuple (`source_ip`, `source_port`, `destination_ip`, `destination_port`, `protocol`) within `10.0` seconds (`08:05:05Z` vs `08:05:06Z`, `1.0s` delta).
2. **Exact fields:** `network.source_ip`, `network.source_port`, `network.destination_ip`, `network.destination_port`, `network.protocol`, `event_time_utc`.
3. **Uniqueness:** Ephemeral source port + 5-tuple + tight time delta narrows the match in this fixture, though ephemeral ports can wrap over time.
4. **Another entity:** `FLOW-204-001` lacks `host.asset_id` and `process`, so NAT/DHCP reassignment or another host behind a shared IP could create ambiguity in real environments.
5. **Time window:** `10.0` seconds (`1.0s` observed delta).
6. **Timestamp inaccuracies:** Sensor clock drift or delayed flow ingestion (`08:17:30Z`).
7. **Alternative explanation:** Benign HTTPS upload (`443`) from `artifact-uploader.exe` to a shared QA/staging service IP (`198.51.100.77`).
8. **Evidence changing conclusion:** Unambiguous host-IP lease mapping, flow-to-socket attribution, and packet/TLS/payload inspection showing unexpected destination or data transfer.

### C. DNS Answer-to-Network Flow (`DNS-104-001` / `DNS-109-002` -> `198.51.100.77`)
1. **Why linked:** Both DNS answers include `198.51.100.77` in `dns.answers` within `10.0` seconds of flows to `198.51.100.77`.
2. **Exact fields:** `dns.answers`, `network.client_ip` / `network.source_ip`, `network.destination_ip`, `event_time_utc`.
3. **Uniqueness:** Not unique?`198.51.100.77` is shared across two distinct DNS queries (`repo.qa.example.test` and `metrics.qa.example.test`) and two hosts (`NS-WKS-104` and `NS-WKS-109`).
4. **Another entity:** Yes?any client querying a domain pointing to `198.51.100.77` or using a cached answer can match without initiating the observed flow.
5. **Time window:** `10.0` seconds (`3.0s` for `NS-WKS-104`; `3.0s` for `NS-WKS-109`).
6. **Timestamp inaccuracies:** DNS cache TTL reuse, resolver vs client clock offset, or log collection lag.
7. **Alternative explanation:** Two separate workstations (`NS-WKS-104` and `NS-WKS-109`) legitimately resolving different hostnames hosted behind the same shared IP `198.51.100.77`.
8. **Evidence changing conclusion:** Per-client DNS query logs, SNI/TLS handshake inspection, or reverse/forward infrastructure mapping proving malicious infrastructure or unauthorised access.

### D. Earlier Identity Logon Context (`AUTH-104-001` -> `ASSET-104` / `USER-104`)
1. **Why linked:** `AUTH-104-001` records `USER-104` (`ops.eng1`) on `ASSET-104` prior to endpoint activity on `ASSET-104`.
2. **Exact fields:** `host.asset_id`, `user.id`, `event_time_utc`.
3. **Uniqueness:** Contextual rather than a direct process-to-logon join; multiple sessions or background tasks can run under the same account.
4. **Another entity:** Does not prove `ops.eng1` interactively launched every child process or connection (`USER-109` has a separate logon on `ASSET-109`).
5. **Time window:** Preceding session context (`08:00:00Z` logon before `08:05:00Z` process start).
6. **Timestamp inaccuracies:** Delayed ingestion (`08:18:45Z`) or identity provider vs endpoint clock offset.
7. **Alternative explanation:** Normal engineering session by `ops.eng1` starting a scheduled or manual QA build job.
8. **Evidence changing conclusion:** Session/token theft indicators, anomalous source IP/MFA/auth logs, or confirmation of unauthorised account use.
