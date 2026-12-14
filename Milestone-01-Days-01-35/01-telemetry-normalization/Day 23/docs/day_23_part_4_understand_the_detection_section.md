# Day 23 — Part 4: Understand the Detection Section

## Getting to the Core of a Sigma Rule

If `logsource` tells Sigma *which log stream* to inspect, the `detection` section is the real engine of the rule. This is where I define **what event attributes** need to appear in a log entry and **how those criteria combine** using boolean logic (`AND`, `OR`, `NOT`) and modifiers.

A simple starting example looks like this:

```yaml
detection:
    selection:
        EventID: 4625

    condition: selection
```

Here, there are two essential parts:
1. A named search identifier (`selection`) describing the field and value to match.
2. A required `condition` line stating that `selection` must match for the rule to trigger on an event.

When I read or review a Sigma rule, I find it easiest to start from the bottom at `condition:` to see the overall logic, and then look up at each named identifier (`selection`, `filter`, and so on) to check the exact field rules.

---

## 4.1 Selections — Single Fields and Implicit `AND` Logic

### What a Selection Is and How It Works

A **selection** is a named block under `detection:` that describes the event characteristics I want to match.

For a single field:

```yaml
detection:
    selection:
        EventID: 4625

    condition: selection
```

This looks for events where `EventID` equals `4625`.

When I include **multiple different fields** inside the **same** selection mapping:

```yaml
detection:
    selection:
        EventID: 4625
        LogonType: 10

    condition: selection
```

In a standard Sigma selection, different fields inside the same block are joined using **logical `AND`**:

```text
EventID = 4625
       AND
LogonType = 10
```

Both conditions must match on the same event.

### Why This Matters in Practice

Combining fields with `AND` is how I make a broad event much more specific. For instance, Windows Event ID `4625` (failed logon) happens routinely across normal networks, whereas pairing `EventID: 4625` with `LogonType: 10` narrows the focus specifically to failed remote interactive (RDP) logon attempts. At the same time, I have to be careful: if one of those fields does not exist in my actual telemetry or uses a different field name, requiring both with `AND` means the rule will never match.

---

## 4.2 `OR` Logic — Lists of Values Under One Field

### How Sigma Expresses Alternatives

When I want a single field to match **any one** of several values, Sigma uses a YAML list:

```yaml
detection:
    selection:
        EventID:
            - 4624
            - 4625

    condition: selection
```

Conceptually, this evaluates as **logical `OR`**:

```text
EventID = 4624
        OR
EventID = 4625
```

Either value can match. Using a list keeps the rule clean and avoids duplicating entire selection blocks when only the value changes.

*(Note to self: by default, a list of values under one field means **OR**. If I ever need **every** value in a list to match on the same field—such as multiple command-line flags appearing together—Sigma uses the `|all` modifier.)*

---

## 4.3 `AND` Logic Across Multiple Selections

### Splitting Logic into Clear, Named Selections

Instead of putting every condition inside one large block, I can define separate named selections and combine them with `and` inside `condition:`:

```yaml
detection:
    selection_event:
        EventID: 4625

    selection_type:
        LogonType: 10

    condition: selection_event and selection_type
```

Here, both `selection_event` **and** `selection_type` must match on the event.

### Why Separate Selections Help

* **Readability:** Giving each piece a clear name (`selection_event`, `selection_type`, `selection_process`, `selection_network`) makes complex rules much easier for another analyst to understand during code review.
* **Reusability:** Once a selection is named cleanly, I can combine it with `or`, `not`, and parentheses in `condition:` without repeating the underlying fields.

---

## 4.4 `NOT` Logic — Careful Exclusions with Filters

### How Exclusions Work

Sigma allows me to exclude known benign events using `not` in `condition:`:

```yaml
detection:
    selection:
        EventID: 4625

    filter:
        AccountName: SYSTEM

    condition: selection and not filter
```

This matches events that satisfy `selection` (`EventID: 4625`) while excluding events that match `filter` (`AccountName: SYSTEM`).

### Why I Must Treat Exclusions with Caution

Exclusion logic is powerful, but it is also one of the easiest ways to create blind spots in a detection:
* **Wrong fields hide real threats:** If I exclude a broad account, host, or path without thinking through abuse scenarios, an attacker operating from that account or path can blend in undetected.
* **Never exclude lazily just to quiet a rule:** If a rule is noisy, the right response is to understand *why* it is noisy and refine the detection logic—not to hide inconvenient events with broad `not` blocks.
* **Document every exclusion:** Whenever I write a `filter` and use `not`, I need to write down *what* is being excluded, *why* it is expected in normal operations, and *what limitation* that exclusion introduces.

---

## 4.5 Multiple Selections — Combining Distinct Patterns with `OR`

### Matching Alternative Behaviors

When an activity can appear under different event IDs or patterns, I can define multiple selections and join them with `or`:

```yaml
detection:
    selection_a:
        EventID: 4625

    selection_b:
        EventID: 4740

    condition: selection_a or selection_b
```

This matches if either `selection_a` (`EventID: 4625`, failed logon) **or** `selection_b` (`EventID: 4740`, user account locked out) occurs.

When mixing `and`, `or`, and `not` in more complex rules, using parentheses—such as `(selection_a or selection_b) and not filter`—keeps the evaluation order explicit and prevents logic mistakes.

---

## 4.6 Wildcards and Field Modifiers (`|endswith`)

### Matching Flexible Values Safely

Full file paths and strings often vary across machines and user profiles. Sigma handles partial and pattern-based matching using **modifiers** attached after the field name with a pipe `|`:

```yaml
detection:
    selection:
        Image|endswith: '\notepad.exe'

    condition: selection
```

The `|endswith` modifier matches values ending with `\notepad.exe` regardless of the prefix directory (such as `C:\Windows\System32\notepad.exe` or `C:\Windows\notepad.exe`).

Other common modifiers I will encounter as I write more rules include:
* `|startswith`: Matches the start of a string.
* `|contains`: Matches a substring anywhere in the field value.
* `|all`: Requires every item in a list to match instead of just one.
* `|cidr`: Matches IP addresses against a CIDR network block.
* `|re`: Evaluates a regular expression.
* `|exists`: Checks whether a field is present (`true`) or missing (`false`).

### Guardrails for Wildcards and Modifiers

While modifiers like `|endswith` and `|contains` make rules flexible across varying paths, overly broad wildcard matching can increase noise and slow down searches depending on the SIEM backend. I should use modifiers purposefully, match enough path/string context to avoid accidental collisions, and always check how the converted query looks in Splunk SPL.

---

## How I Will Practice Part 4, Career Relevance, and Key Notes

### Step-by-Step Hands-On Practice

1. Start with a single-field `selection` (`EventID: 4625`) and `condition: selection`.
2. Add a second field (`LogonType: 10`) in the same mapping to practice implicit `AND`.
3. Use a YAML list (`- 4624`, `- 4625`) under one field to practice `OR`.
4. Split conditions into `selection_event` and `selection_type` and combine them using `and`, `or`, and parentheses.
5. Add a `filter` block with `and not filter`, and write a clear note justifying why that exclusion is safe and what it might miss.
6. Write a path-matching selection using `Image|endswith: '\notepad.exe'` and verify how it translates when converted to SPL.

### How This Applies in the Job Market (SOC & Detection Engineering)

In technical interviews for SOC analyst, detection engineer, and security engineering roles—including at larger or global tech companies—interviewers routinely test whether candidates truly understand boolean logic and rule precision:
* Can you explain the difference between multiple fields in one selection (`AND`) versus a list under one field (`OR`)?
* Do you understand how a careless `not` filter can blind a detection?
* Can you explain *why* you used a modifier like `|endswith` and how you keep false positives under control?

Being able to explain every line of a `detection:` block clearly—without guessing—shows real engineering discipline.

### What to Document & What I Must Remember

* **What to document in my Day 23 notes:**
  * How single-selection multi-field mappings evaluate (`AND`) compared to lists under a single field (`OR`).
  * How multiple selections combine with `and`, `or`, `not`, and parentheses in `condition:`.
  * Why modifiers like `|endswith` are useful when paths vary, along with noise/performance trade-offs.
  * The exact justification for every `not` exclusion added to a rule.
* **What I must remember:**
  * Different fields in one selection = `AND`; list items under one field = `OR` (unless modified).
  * Never exclude events with `not` just because they are noisy or inconvenient—always document why an exclusion exists.
  * Wildcards and modifiers should match the field type, backend behavior, and real telemetry structure.

## Reference Resources

* [SigmaHQ Conditions Documentation](https://sigmahq.io/docs/basics/conditions.html)
* [SigmaHQ Modifiers Documentation](https://sigmahq.io/docs/basics/modifiers.html)
* [SigmaHQ Rules Documentation](https://sigmahq.io/docs/basics/rules.html)
* [Sigma Rules Specification on GitHub](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-rules-specification.md)