# Evidence Inventory — NS-CASE-034-001

| Evidence ID | Source | Type | Relevance | Limitation |
| :--- | :--- | :--- | :--- | :--- |
| `D34-E001` | Identity | Group change | High | Approval unknown |
| `D34-E002` | Identity | Logon | High | Does not establish human control |
| `D34-E003` | Identity | Change reference | High | Approval unverified (`Not independently verified`) |
| `D34-E004` | Endpoint | Process start | High | Synthetic process identity (`PROC-034-A`, `maint-agent.exe`) |
| `D34-E005` | Endpoint | Child process | High | Process activity alone is not malicious (`inventory-check.exe`) |
| `D34-E006` | Endpoint | Network | High | Payload/content not established; arrived late; duplicate line present in stream |
| `D34-E007` | Endpoint | File | Medium | Verdict `not_determined` |
| `D34-E008` | Endpoint | Process start | Contextual | PID reuse trap (`pid: 4200` on `PROC-034-C` / `analyst-local`) |
| `D34-E009` | Network | Flow observation | High | Does not establish application intent |
| `D34-E010` | Network | DNS | Medium | DNS answer is not proof of destination ownership |
| `D34-E011` | File | Duplicate-like observation | Medium | Do not double-count alongside `D34-E007` |
| `D34-E012` | Sensor | Health | High | Point-in-time health only (`09:06:00Z`) |
| `D34-E013` | Sensor | Visibility gap | High | Limits completeness (`partial_visibility` at `09:18:00Z`) |
