# Day 23 — Part 5: Sigma Modifiers

## Making Detection Logic More Flexible and Precise

Once I know how to build selections and connect them with `AND`, `OR`, and `NOT`, the next natural question is: *what if I do not know the exact full string in a log field?* For example, a program might run from different folder paths, a command line might include extra arguments in different orders, or I might only care whether a field exists at all.

That is what **Sigma modifiers** solve. A modifier attaches directly to a field name using the pipe character (`|`) and changes how Sigma matches or transforms that field's value:

```yaml
detection:
    selection:
        CommandLine|contains: 'example'

    condition: selection
```

Instead of requiring `CommandLine` to equal `'example'` word for word, `|contains` tells Sigma to look for `'example'` as a substring inside `CommandLine`.

I can also chain compatible modifiers from left to right—such as `CommandLine|contains|all:`—and Sigma applies them in that order.

---

## The 5 Core Modifiers I Am Focusing on Today

There are many modifiers in the Sigma specification, so rather than trying to memorize all of them on day one, I am focusing on mastering the five most practical ones first: `contains`, `startswith`, `endswith`, `exists`, and `all`.

### 1. `contains` — Substring Matching

* **What it does:** Matches when the specified string appears anywhere inside the target field (conceptually like wrapping wildcards around the value, `*value*`).
* **Why I use it:** Command-line flags, URLs, and registry strings usually appear inside longer strings rather than standing alone.
* **Example:**
  ```yaml
  detection:
      selection:
          CommandLine|contains: 'whoami'

      condition: selection
  ```
* **Practical caution:** Because `contains` matches anywhere in a string, short substrings can trigger noisy false positives on unrelated words. Including surrounding spaces or flag prefixes (like `' -enc '` instead of just `'enc'`) helps keep matches cleaner.

### 2. `startswith` — Prefix Matching

* **What it does:** Matches when the field value begins with the specified text.
* **Why I use it:** Useful when I want to match events originating from a specific parent folder, registry hive, or path prefix regardless of the file name underneath it.
* **Example:**
  ```yaml
  detection:
      selection:
          Image|startswith: 'C:\Users\Public\'

      condition: selection
  ```
* **Practical caution:** Drive letters or user profile paths can vary across systems, so I should verify how paths appear in my target environment before relying strictly on a hard-coded drive prefix.

### 3. `endswith` — Suffix Matching

* **What it does:** Matches when the field value ends with the specified text.
* **Why I use it:** Especially helpful for matching executable names or file extensions when full directory paths vary across machines or Windows architectures (such as `System32` vs. `SysWOW64`).
* **Example:**
  ```yaml
  detection:
      selection:
          Image|endswith: '\powershell.exe'

      condition: selection
  ```
* **Practical caution:** Including the leading backslash (`'\powershell.exe'` rather than `'powershell.exe'`) avoids accidentally matching an unrelated binary whose name merely ends in those letters.

### 4. `exists` — Checking Field Presence or Absence

* **What it does:** Checks whether a specific field exists (`true`) or does not exist (`false`) in an event, regardless of its exact value.
* **Why I use it:** Helpful when an optional security field only appears during certain operations, or when I want to check whether expected telemetry fields are missing.
* **Example:**
  ```yaml
  detection:
      selection:
          UserName|exists: true

      condition: selection
  ```
* **Practical caution:** `exists: true` checks whether the field is present in the event structure, and how empty or null values behave can vary across log parsers and SIEM backends—so testing against real sample events is essential.

### 5. `all` — Requiring Every Value in a List (`AND` Instead of `OR`)

* **What it does:** Changes the default `OR` behavior of a multi-item list on a single field into **`AND`**, requiring every item in the list to match on that same field.
* **Why I use it:** Command-line arguments or parameters can appear in different orders depending on how a script or user invokes a tool. Using `|contains|all` ensures all expected pieces appear without forcing a rigid single-order string.
* **Example:**
  ```yaml
  detection:
      selection:
          CommandLine|contains|all:
              - 'net '
              - 'user '
              - '/add'

      condition: selection
  ```
* **Practical caution:** I should only use `|all` on a list containing two or more items—attaching `|all` to a single-item list is redundant and violates Sigma rule conventions.

---

## Other Modifiers Worth Recognizing When Reading Public Rules

Even though I am concentrating on the five modifiers above today, knowing what the others do helps me read SigmaHQ rules without getting confused:

| Modifier | Purpose |
| :--- | :--- |
| **`re`** | Applies regular-expression matching (supports flags such as `re\|i` for case-insensitive matching). |
| **`cidr`** | Matches IPv4 or IPv6 addresses against network CIDR ranges (for example, `10.0.0.0/8`). |
| **`base64` / `base64offset`** | Matches Base64-encoded variants of a plaintext string (`base64offset` accounts for byte-alignment offsets). |
| **`cased`** | Enforces case-sensitive matching where supported (Sigma string matching is case-insensitive by default). |
| **`windash`** | Expands Windows command-line flag prefixes across `-`, `/`, and related dash characters. |
| **`gt`, `gte`, `lt`, `lte`, `neq`** | Performs numeric comparisons (`>`, `>=`, `<`, `<=`) and inequality checks (`!=`). |

---

## Important Compatibility Reality: Why Converted Queries Must Be Tested

One critical lesson I need to keep front and center is that **not every modifier behaves identically across every SIEM backend**:

* **Different query capabilities:** Some SIEM query languages express wildcards, regexes, case sensitivity, or field-existence checks differently than others.
* **Backend-specific translation details:** `pySigma` and its backend plugins (such as the Splunk backend) translate modifiers according to their pipeline rules, which may require specific field mappings or adjustments.
* **Field extraction differences:** Even a cleanly translated `UserName|exists: true` query will not match anything in Splunk if the actual log schema uses a different field name (such as `user.name` in JSON events).

Because of this, **a successful conversion command never guarantees a working detection**. I always need to inspect the generated Splunk SPL and test it against realistic sample events.

---

## How I Will Practice Part 5, Career Relevance, and Key Notes

### Step-by-Step Hands-On Practice

1. Write a small test rule using `Image|endswith` and `CommandLine|contains`, convert it to Splunk SPL, and read the generated query line by line.
2. Build a multi-flag command detection using `CommandLine|contains|all` with two or more values and verify that the converted SPL requires all of them together.
3. Test `exists: true` on a field present in my synthetic test data and confirm how Splunk evaluates it.
4. Compare the converted SPL against my actual sample event fields so I catch any field-name mismatches early.

### How This Applies in the Job Market (SOC & Detection Engineering)

In technical interviews for SOC analyst, detection engineer, and security engineering roles—including at larger or global tech companies—reviewers look for practical precision rather than blind rule copying:

* Choosing `|endswith: '\powershell.exe'` over a loose `|contains: 'powershell'` shows awareness of false-positive reduction.
* Knowing when to pair `|contains|all` handles argument-order variations cleanly without brittle regexes.
* Explaining *why* a converted Sigma rule still has to be verified against real log schemas and backend behavior shows strong engineering judgment.

### What to Document & What I Must Remember

* **What to document in my Day 23 notes:**
  * How modifiers attach using `|` and how modifier chaining works (`field|mod1|mod2`).
  * Clear definitions and examples for `contains`, `startswith`, `endswith`, `exists`, and `all`.
  * Why backend compatibility varies across SIEMs and why converted queries must always be tested against sample data.
* **What I must remember:**
  * Master `contains`, `startswith`, `endswith`, `exists`, and `all` first before reaching for complex regexes.
  * `|all` changes a multi-value list from `OR` to `AND` (never use it on a single-item list).
  * Sigma string matching is case-insensitive by default unless `|cased` is used.
  * Successful rule conversion does not prove detection accuracy—always inspect the converted SPL and test it against realistic events.

## Reference Resources

* [SigmaHQ Modifiers Documentation](https://sigmahq.io/docs/basics/modifiers.html)
* [Sigma Specification: Value Modifiers Appendix](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-appendix-modifiers.md)
* [Sigma Rules Specification](https://sigmahq.io/sigma-specification/specification/sigma-rules-specification.html)
* [pySigma Splunk Backend Repository](https://github.com/SigmaHQ/pySigma-backend-splunk)