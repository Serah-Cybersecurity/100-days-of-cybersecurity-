# Day 28 Lab B — Independent Workstation Review Design (`NS-WKS-028`)

## 1. Scenario & Synthetic Data Discipline
- **Scenario Context:** Fictional Northstar Services service-desk request to review general endpoint state for workstation `NS-WKS-028` experiencing intermittent system problems—strictly read-only, without remediation or incident declaration.
- **Synthetic Data Origin:** Executed locally on a Windows training workstation and explicitly tagged with `target_identifier = "NS-WKS-028"` and `data_origin = "synthetic_scenario_model_on_training_host"`. This models the `NS-WKS-028` review scenario on a local training host rather than claiming direct collection from a separate remote `NS-WKS-028` machine.

## 2. Independent Architecture (Distinct from Lab A)
- **Script & Parameters:** `src/day28/Invoke-WorkstationReview.ps1` uses `[CmdletBinding()]`, `Set-StrictMode -Version Latest`, and named parameters (`-ScenarioHost`, `-LookbackHours`, `-MaxSystemEvents`, `-OutputJsonPath`, `-OutputHashPath`).
- **Probe Structure:** Organizes output under `probes` (`os_and_uptime`, `selected_services`, `recent_system_events`) with `probe_id`, `status`, `probed_at_utc`, `record_count`, `records`, and `error_message`, differing from Lab A's `sections` schema.
- **OS & Elapsed Uptime:** Queries `Win32_OperatingSystem` via `Get-CimInstance` and calculates elapsed uptime (`$nowUtc - $bootUtc`) in days, hours, and formatted `Xd Yh Zm` alongside UTC timestamps.
- **Service Presence Check (6 Services):** Queries `WinDefend`, `MpsSvc`, `wuauserv`, `EventLog`, `Dnscache`, and `LanmanWorkstation` via a single `Win32_Service` filter and explicitly records `present = $false` (`state = 'NotFound'`) for any requested service not returned.
- **Bounded System Events & Status Semantics:** Queries `System` events over `-LookbackHours` (default `12`) capped by `-MaxSystemEvents` (default `25`), distinguishing `SUCCESS`, `EMPTY` (including matching "no events found" conditions with `record_count = 0` and `error_message = $null`), and `ERROR` (actual exceptions with `error_message` populated).

## 3. Operational Constraints & Integrity Limits
- **Read-Only Discipline:** Performs no service/firewall/registry changes, no permission bypasses, no remote connections, and no unbounded log exports.
- **Integrity & Validation:** Writes UTF-8 without BOM JSON and an ASCII `.sha256.txt` file via `Get-FileHash -Algorithm SHA256`, paired with structural validation saved in `reports/day28/processed/NS-WKS-028-validation.txt`. Matching SHA-256 digests confirm file integrity since hashing—not clock accuracy, formal chain of custody, or factual endpoint truth.