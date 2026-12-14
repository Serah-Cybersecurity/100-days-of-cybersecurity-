# Entity-Link Analysis — NS-CASE-034-001

| Relationship | Records | Fields Used | Strength | Uncertainty |
| :--- | :--- | :--- | :--- | :--- |
| Identity change to service account | `D34-E001` -> `D34-E002` | `target_id` / `user_id`, `host_asset_id` / `hostname` | Strong synthetic identity match | Does not prove why the change occurred |
| Service account to process | `D34-E002` -> `D34-E004` | `user_id`, `session_id`, `host_asset_id` | Strong synthetic session-context match | Does not prove the account was authorised |
| Parent to child process | `D34-E004` -> `D34-E005` | `parent_process_id` / `process_id` (`PROC-034-A` -> `PROC-034-B`) | Exact synthetic process-entity match | Process relationship does not prove malicious intent |
| Child process to network event | `D34-E005` -> `D34-E006` | `process_id` (`PROC-034-B`), `host_asset_id` | Exact synthetic process-entity match | Does not establish contents or purpose of communication |
| Endpoint to network sensor | `D34-E006` -> `D34-E009` | Asset/host, destination IP/port, protocol, nearby time (`09:12:00Z` vs `09:12:02Z`) | Corroborating approximate time match | Different sensor perspectives; not necessarily independent proof of application data |
| DNS to network observation | `D34-E010` -> `D34-E009` | Asset/host, answer/destination IP (`203.0.113.44`), nearby time | Approximate match | Shared infrastructure and DNS caching may complicate attribution |
| File observation to endpoint process | `D34-E005` -> `D34-E007` | `process_id` (`PROC-034-B`), `host_asset_id` | Exact synthetic process association | File observation does not prove execution |
| Duplicate-like file observation | `D34-E007` to `D34-E011` | `file_name` (`inventory-report.dat`), `file_path`, asset/host, `09:13:00Z` | Duplicate-like representation | Must not be counted as two independent file events |
| PID reuse non-match | `D34-E005` to `D34-E008` | Numeric `pid` `4200` only | Weak and rejected | Different process entities (`PROC-034-B` vs `PROC-034-C`), users (`svc-maint` vs `analyst-local`), and sessions |
