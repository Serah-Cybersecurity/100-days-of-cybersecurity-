# Parts 15–18 — Assessments G, H, I, and J

## Part 15 — Assessment G: Practical Python Engineering and Troubleshooting (10 Marks)
- **Exercise 1 (`process_record`):** Assumes `"timestamp"`, `"host"`, and `"process_name"` exist; raises `KeyError` when missing; lacks timezone/UTC validation; drops raw/provenance context; fails on valid network events lacking `"process_name"`. Fixes: validate types and required keys explicitly, branch by event schema (`process` vs. `network`), normalize offset-aware timestamps to UTC while rejecting naive strings, and preserve raw evidence/provenance.
- **Exercise 2 (Validation design):** Separate common required fields, `process`-specific fields (`process_name`, `process_pid`), `network`-specific fields (`src_ip`, `dst_ip`, `dst_port`), optional fields, and malformed values—quarantining or rejecting bad inputs rather than guessing.
- **Exercise 3 (Test coverage):** Passing happy-path `process` tests only prove basic valid process handling—not negative cases, missing/conditional fields, alternative schemas, invalid/naive timestamps, duplicates, or empty/malformed batches.
- **Exercise 4 (Implementation evidence):** Document `telemetry_validator.py` and `test_telemetry_validator.py` with input/output behavior, validation rules, actual test execution output, and limitations (synthetic test inputs; no production SIEM/EDR integration).

## Part 16 — Assessment H: Cross-Platform Transfer (5 Marks)
1. **SSH auth logs:** Show recorded authentication attempts/outcomes, account/service, timestamp, and logged source details—not human physical presence or intent.
2. **Process listing (`ps` / `/proc`):** Live/recent snapshot; misses short-lived processes that exited earlier, can reflect PID reuse, and lacks full execution history without audit/EDR logging.
3. **Socket info (`ss`):** Shows listening/active sockets, addresses/ports, states, and process mappings (subject to permissions)—not payload content, data sensitivity, authorization, or exfiltration.
4. **Empty SSH journal output:** May reflect unit name (`ssh` vs. `sshd`), log rotation/retention/volatile journal storage, permissions, or alternate log files—not proof of zero logins.
5. **Windows vs. Linux fields:** Linux kernel/audit/daemon/journal fields differ from Windows Event Logs; assuming identical field names causes missed telemetry or false assumptions.

## Part 17 — Assessment I: Professional Judgement (5 Marks)
1. **Incomplete telemetry on suspicious activity:** Do not close as benign without proof or declare a confirmed incident without evidence; investigate/escalate appropriately while recording gaps.
2. **Process and network event close in time:** Proximity alone is not causation; verify via process/socket/session lineage, timestamps, and network/host context.
3. **Healthy sensor with missing expected telemetry:** Check audit/sensor configuration, exclusions/filters, buffering/lag, clock sync, permissions, and retention before assuming complete visibility.
4. **Positive-only detection tests:** Unvalidated for false positives and edge cases until negative, boundary, missing-field, malformed, and duplicate tests are run.
5. **High impact + weak evidence:** Keep Impact and Confidence separate—do not inflate confidence from high impact; escalate/investigate with clear unknowns.

## Part 18 — Assessment J: Evidence and Portfolio Verification (5 Marks)
- **Evidence categories:** Pair claims with inspectable artifacts (source code, test files, test outputs, sample inputs/outputs, investigation reports, detection specs, screenshots, explanations, honest limitations).
- **8 Verification Rules:** Never claim test/command success without actual output, never equate file existence with working code, never call an investigation complete when key evidence is missing, do not use screenshots in place of required code, redact sensitive paths/credentials, label synthetic data clearly, and preserve reproducibility.
