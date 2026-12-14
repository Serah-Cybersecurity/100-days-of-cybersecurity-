# Lab C — Tier 1 SOC Workflow, Guardrails & Escalation (Case NS-2026-027)

> **Training Scope Notice:** Everything in this note is based on synthetic Windows security training records (`NS-2026-026` and `NS-2026-027`) created in my local lab repository (`C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`). No real organization, real endpoint, real user, or live security incident is involved, and no Windows security settings or containment actions were changed.

## 1. Purpose & Tier 1 Role Summary

In a real Security Operations Center (SOC) ingesting alerts from Endpoint Detection and Response (EDR) tools and a SIEM, a Tier 1 analyst is the front-line investigator responsible for structured initial triage rather than making unilateral high-impact incident response decisions. My core responsibilities at Tier 1 are:

* Performing accurate, repeatable initial triage rather than guessing or copying a raw alert severity without context.

* Following approved Standard Operating Procedures (SOPs) and decision guardrails.

* Keeping clear, reproducible case notes so another analyst can verify my reasoning without redoing my work.

* Maintaining case ownership until properly transferred or escalated with a factual, actionable briefing.

## 2. Applying the Eight-Step Tier 1 Operational Workflow to `NS-2026-027`

To make sure I didn't jump between files or skip basic checks, I walked through the eight-step Tier 1 loop against my Lab B case (`NS-2026-027`), after verifying both `case_NS-2026-026.json` and `case_NS-2026-027.json` with `src\day26\validate_case.py` and passing all 7 unit tests in `tests\test_day26_case.py` (`OK` in `0.002s`):

| Step | Analyst Activity | Judgement Question | How I Executed It on `NS-2026-027` | 
| ----- | ----- | ----- | ----- | 
| **1. Intake** | Open the alert and record the alert ID | *Is this new or a duplicate?* | Logged synthetic alert `ALT-NS-2026-027` (received `2026-11-27T02:18:00Z`) as a distinct new case `NS-2026-027` (`created_at_utc: 2026-11-27T02:20:00Z`) instead of duplicating or mutating `NS-2026-026`. | 
| **2. Scope** | Identify the affected host and account | *Is the asset business-critical?* | Pinned down single synthetic workstation `NS-WKS-022`, account `svc_test02`, logon ID `0x8B2`, process GUID `{TRAINING-PROC-027}`, and documentation IP `198.51.100.27`. | 
| **3. Validate** | Check the underlying telemetry | *Does the event actually support the alert?* | Validated `data\training\day26\case_NS-2026-027.json` with `validate_case.py` (`$LASTEXITCODE` = `0`) and confirmed what is present versus missing: only a summary alert record exists, with no raw command line, parent process chain, or network log attached. | 
| **4. Context** | Review related authentication and endpoint events | *Is the activity expected in context?* | Noted the off-hours window (`2026-11-27T02:15:00Z`) and the `svc_test02` account naming pattern, recognizing that schedule/maintenance confirmation and surrounding host logs are needed before deciding whether it was routine testing or unauthorized execution. | 
| **5. Prioritise** | Apply the organisation's priority matrix | *How quickly must the case be handled?* | Assigned `P3` (`initial assessment`) because compromise is unconfirmed, scope is limited to a single synthetic host (`NS-WKS-022`), and confidence is constrained by incomplete telemetry—avoiding inflating severity ahead of evidence. | 
| **6. Document** | Record observations and evidence | *Can the next analyst reproduce my reasoning?* | Separated 3 factual observations from 2 testable hypotheses, kept `findings` empty (`[]`), documented 2 labelled evidence entries (`EV-027-001` and `EV-027-002`), and listed 3 concrete next actions. | 
| **7. Decide** | Continue, monitor, escalate or close | *Am I authorised to make this decision?* | Kept `status` as `Open` (`updated_at_utc: 2026-11-27T02:25:00Z`, `analyst01`) for further verification and prepared a structured escalation draft (`reports\day26\escalation_NS-2026-027.md`) within Tier 1 authority without taking unilateral containment action. | 
| **8. Handover** | Send a concise case update | *Does the recipient know exactly what to do next?* | Produced `reports\day26\handover_NS-2026-027.md` and `reports\day26\escalation_NS-2026-027.md` with clear status, completed checks, unanswered questions, and specific next steps. | 

## 3. Tier 1 Operational Guardrails Followed

Knowing where Tier 1 authority stops is just as important as knowing how to query logs. Taking high-impact actions without authorization can disrupt business operations, tip off an active adversary, or destroy volatile evidence. Throughout this exercise—and as a rule at Tier 1—I did **not** independently:

* Disable an employee or service account (`svc_test02` or `analyst01`).

* Isolate a production endpoint (`NS-WKS-022` or `NS-WKS-014`) or shut down any system.

* Delete files or Windows event logs.

* Modify firewall rules or Windows security settings.

* Reset user or service credentials.

* Notify external customers, regulators, or law enforcement.

## 4. Verification & Repository State (Matching Screenshots)

Before finalizing my Lab C escalation artifact (`reports\day26\escalation_NS-2026-027.md`), I verified my local repository state from `C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`:

* **Schema & Semantic Validation:**

  * `python src\day26\validate_case.py data\training\day26\case_NS-2026-026.json` → `Validation passed for case 'NS-2026-026'`

  * `python src\day26\validate_case.py data\training\day26\case_NS-2026-027.json` → `Validation passed for case 'NS-2026-027'`

* **Automated Unit Tests:**

  * `python -m unittest discover -s tests -p "test_day26_case.py" -v` → `Ran 7 tests in 0.002s` (`OK`)

* **Artifacts Verified on Disk (`Get-ChildItem`):**

  * `reports\day26\escalation_NS-2026-027.md` (`2,004` bytes)

  * `reports\day26\handover_NS-2026-027.md` (`4,615` bytes)

  * `data\training\day26\case_NS-2026-026.json` (`2,183` bytes)

  * `data\training\day26\case_NS-2026-027.json` (`3,923` bytes)

  * `src\day26\validate_case.py` (`7,560` bytes) and `src\day26\__init__.py` (`0` bytes)

  * `tests\test_day26_case.py` (shown untracked `??` in `git status -s`)

## 5. Escalation Message (`reports/day26/escalation_NS-2026-027.md`)

Below is the exact structured escalation message saved in `reports\day26\escalation_NS-2026-027.md`:

```
Subject: Escalation — Case NS-2026-027

Case ID: NS-2026-027
Priority: P3 (initial assessment)
Affected asset: NS-WKS-022
Affected account: svc_test02

Summary:
Synthetic alert ALT-NS-2026-027 reported off-hours utility activity around
2026-11-27T02:15:00Z involving workstation NS-WKS-022 and account svc_test02,
with incomplete telemetry in the initial record.

Work completed:
- Registered case NS-2026-027 and validated data/training/day26/case_NS-2026-027.json
  using src/day26/validate_case.py (exit code 0).
- Recorded affected asset (NS-WKS-022), account (svc_test02), and synthetic
  identifiers (0x8B2, {TRAINING-PROC-027}, 198.51.100.27).
- Documented three observations, two competing hypotheses, two labelled evidence
  entries (EV-027-001, EV-027-002), and three testable next actions.
- Identified missing full command-line, parent-process, and corroborating
  authentication/network logs.

Current assessment:
The available information is insufficient to establish unauthorized access,
account compromise, or multi-host impact.

Outstanding questions:
- Was an authorized maintenance job or automated test scheduled or executed
  under svc_test02 around 2026-11-27T02:15:00Z?
- What do Windows authentication, process creation, and network logs around
  02:15Z show for NS-WKS-022, 0x8B2, and {TRAINING-PROC-027}?
- Does svc_test02 or IP 198.51.100.27 appear on any other hosts during the
  surrounding time window?

Requested action:
Review surrounding authentication and endpoint/service logs for NS-WKS-022 and
svc_test02 around 2026-11-27T02:15:00Z, verify service/test expectations, and
advise whether further investigation or containment escalation is required.

Limitations:
This is synthetic training material using fictional identifiers and documentation
IP 198.51.100.27. No real endpoint was examined, no live log source was queried,
and no containment or Windows configuration action was performed.
```