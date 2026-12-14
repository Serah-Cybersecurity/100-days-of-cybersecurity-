# Case Summary — Lab C / NS-2026-027

> **Training Scope Notice:** This summary is based strictly on synthetic Windows security training records (`NS-2026-026` and `NS-2026-027`) in my local lab repository (`C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`). No real organization, real endpoint, real user, or live security incident is involved, and no Windows security settings or containment actions were performed.

## 1. Case ID and Title

* **Case ID:** `NS-2026-027`

* **Title:** Off-Hours Service Utility Alert ALT-NS-2026-027 on NS-WKS-022 (Lab C Tier 1 Triage & Escalation Review)

* **Alert Reference & Timestamps (UTC):** Alert `ALT-NS-2026-027` received at `2026-11-27T02:18:00Z` for off-hours activity around `2026-11-27T02:15:00Z`; case created `2026-11-27T02:20:00Z` and updated `2026-11-27T02:25:00Z` under owner `analyst01`.

## 2. Initial Priority and Selection Rationale

* **Initial Priority:** `P3` (`initial assessment`)

* **Why I Selected `P3`:** Compromise is unconfirmed, the initial alert names only a single workstation (`NS-WKS-022`) and account (`svc_test02`), and my confidence is limited by missing command-line, parent-process, and raw endpoint/network logs. Assigning `P3` gives the off-hours alert (`02:15Z`) structured Tier 1 follow-up without inflating severity ahead of supporting evidence.

## 3. Current Status

* **Current Status:** `Open` (triaging / escalation draft prepared in `reports\day26\escalation_NS-2026-027.md`, with `findings` empty `[]` and no unauthorized containment actions taken).

* **Validation & Test Status (Verified in PowerShell):**

  * `python src\day26\validate_case.py data\training\day26\case_NS-2026-026.json` → passed (`Validation passed for case 'NS-2026-026'`)

  * `python src\day26\validate_case.py data\training\day26\case_NS-2026-027.json` → passed (`Validation passed for case 'NS-2026-027'`)

  * `python -m unittest discover -s tests -p "test_day26_case.py" -v` → passed all 7 tests in `0.002s` (`OK`)

## 4. Asset and Account Scope

* **Affected Asset:** `NS-WKS-022` (fictional workstation)

* **Affected Account & Case Owner:** `svc_test02` (affected account); `analyst01` (case owner / analyst)

* **Associated Identifiers & IP:**

  * **Logon ID:** `0x8B2`

  * **Process GUID:** `{TRAINING-PROC-027}`

  * **IP Address:** `198.51.100.27` (RFC 5737 documentation IP address)

## 5. Observations

Strictly what is shown in the synthetic alert context and verified repository state:

* Synthetic alert `ALT-NS-2026-027` was received at `2026-11-27T02:18:00Z` referencing off-hours activity around `2026-11-27T02:15:00Z` on workstation `NS-WKS-022` involving account `svc_test02`.

* The synthetic record lists logon ID `0x8B2`, process GUID `{TRAINING-PROC-027}`, and IP address `198.51.100.27`.

* Full command lines, parent process chains, and raw Windows authentication, process creation, or network logs are not attached in the initial alert record.

* `Get-ChildItem` on `reports\day26`, `data\training\day26`, and `src\day26` confirms `escalation_NS-2026-027.md` (`2,004` bytes), `handover_NS-2026-027.md` (`4,615` bytes), `case_NS-2026-026.json` (`2,183` bytes), `case_NS-2026-027.json` (`3,923` bytes), `validate_case.py` (`7,560` bytes), and `__init__.py` (`0` bytes) are present, while `git status -s` shows `tests/test_day26_case.py` untracked (`??`) alongside earlier `day-23`/`day-25` working-tree items.

## 6. Hypotheses

Plausible explanations that still need testing, kept distinct from observations:

* **Hypothesis 1 (Authorized Maintenance or Automated Test):** An authorized scheduled maintenance job or automated testing script ran under `svc_test02` on `NS-WKS-022` around `2026-11-27T02:15:00Z` without an updated maintenance calendar entry.

* **Hypothesis 2 (Unauthorized Execution):** An unauthorized user or script executed activity using `svc_test02` on `NS-WKS-022` around `2026-11-27T02:15:00Z` without prior approval.

## 7. Evidence Reviewed

* **`EV-027-001`** (`data/training/day26/case_NS-2026-027.json`, `type: synthetic_alert_record`, `is_original: true`, `collected_at_utc: 2026-11-27T02:20:00Z`): Synthetic alert summary payload for `ALT-NS-2026-027` referencing `NS-WKS-022` and `svc_test02` around `2026-11-27T02:15:00Z`. **Limitation:** Synthetic training record only; lacks full command line, parent process hierarchy, and network connection logs.

* **`EV-027-002`** (`reports/day26/handover_NS-2026-027.md`, `type: triage_handover_note`, `is_original: false`, `collected_at_utc: 2026-11-27T02:25:00Z`): Derived shift handover note capturing initial observations, hypotheses, decision reasoning, and telemetry gaps. **Limitation:** Derived summary of synthetic training context; does not add independent raw logs.

* **Supporting Escalation & Validation Artifacts:** `reports/day26/escalation_NS-2026-027.md`, `src/day26/validate_case.py`, and `tests/test_day26_case.py`.

## 8. Decisions and Reasoning

* **Decision (`2026-11-27T02:25:00Z`, `analyst01`):** Keep `status` as `Open` and `priority` at `P3`, continue structured triage, and prepare a factual escalation note (`reports\day26\escalation_NS-2026-027.md`) without executing unauthorized containment actions.

* **Why Continue Triage Rather Than Prematurely Closing or Escalating as Confirmed Compromise:** Closing the case now would skip checking off-hours (`02:15Z`) activity where command-line, parent-process, and corroborating logs are missing. Conversely, escalating as a confirmed breach or isolating/disabling assets on my own would exceed Tier 1 authority and outrun the current evidence, since unauthorized access, privilege abuse, and multi-host spread are not established.

## 9. Outstanding Questions

* Was an authorized maintenance job or automated test scheduled or executed under `svc_test02` around `2026-11-27T02:15:00Z`?

* What do Windows authentication, process creation, and network logs around `2026-11-27T02:15:00Z` show for `NS-WKS-022`, logon ID `0x8B2`, and process GUID `{TRAINING-PROC-027}`?

* Does `svc_test02` or IP address `198.51.100.27` appear on any other hosts or identity/network logs during the surrounding window?

* What is the normal off-hours activity baseline for `svc_test02` and `NS-WKS-022`?

## 10. Recommended Next Actions

1. **Query host authentication, process creation, and network logs** around `2026-11-27T02:15:00Z` on `NS-WKS-022` for account `svc_test02`, logon ID `0x8B2`, and process GUID `{TRAINING-PROC-027}`.

2. **Confirm maintenance or test expectations** with the system or service owner for `svc_test02` and `NS-WKS-022` around `2026-11-27T02:15:00Z`.

3. **Check cross-host and network scope** for `svc_test02` and `198.51.100.27`, update `case_NS-2026-027.json` (`observations`, `hypotheses`, `findings`, `decisions`, `updated_at_utc`) if new evidence is reviewed, and re-run `validate_case.py` and `test_day26_case.py` (`$LASTEXITCODE` = `0`).

### Boundaries & Limitations

* No real endpoint was examined, no live telemetry source was queried, and no account disablement, host isolation, credential reset, firewall change, or Windows configuration change was performed.

* This synthetic record does not prove attacker intent, confirmed compromise, full network scope, or that no other unlogged activity occurred.

* `validate_case.py` verifies JSON syntax, required top-level/nested structure, and allowed status/priority/UTC timestamp rules rather than deep nested checks, timestamp ordering, file hashes, or access controls.