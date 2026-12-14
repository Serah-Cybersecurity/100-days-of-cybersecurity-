# Validating Sigma Rules and Avoiding Common Errors

## Why "Looks Right" Isn't Enough in Detection Engineering

When I first started writing Sigma rules, it was tempting to think that if a file looked neat in my editor—or parsed without crashing in Python—the rule was good to go. Part 13 really drove home why that mindset is risky: **writing YAML that looks correct does not guarantee that it is valid Sigma**.

A rule can have valid YAML syntax yet still fail Sigma schema expectations, use invalid metadata or a duplicate UUID, translate awkwardly into a target SIEM query, or behave unexpectedly against real log data. To build solid engineering habits, I need to treat validation as a set of **separate quality controls** rather than a single quick check.

## Five Separate Quality Controls

One of the clearest takeaways from this part is separating five distinct checks so I don't confuse one pass for full validation:

| Validation Type | What It Checks | Why It Matters |
| :--- | :--- | :--- |
| **YAML syntax** | Whether the file is valid YAML | Catches basic formatting/parser issues like bad indentation, stray tabs, or broken quotes |
| **Sigma schema** | Whether the rule follows Sigma structure | Verifies required sections, field structure, and rule layout against the Sigma specification |
| **Conversion** | Whether the backend can translate the rule | Confirms a backend (such as Splunk) can compile the rule into a target query |
| **Search testing** | Whether the resulting query behaves as intended | Checks that the generated query runs cleanly and aligns with real log fields and data sources |
| **Detection testing** | Whether expected events match and benign cases do not | Validates both true-positive coverage (expected events match) and false-positive control (benign events don't slip in unexpectedly) |

The biggest lesson here is **not assuming a successful conversion is the same as complete rule validation**. Converting a rule only tells me whether a translator could render a query—it doesn't prove the rule is schema-compliant, accurate in search, or well-tested against positive and negative cases.

## How I Inspect and Run `sigma check` on Parrot OS

Inside my `day-23` folder with `.venv` activated, I start by checking the CLI help menus so I see the exact commands and flags supported by my installed `sigma-cli` version:

```bash
sigma --help
sigma check --help
```

Once I confirm the `sigma check` options, I run validation against my Windows rules:

```bash
sigma check rules/windows/windows_failed_logon_event.yml
sigma check rules/windows/windows_account_lockout_event.yml
sigma check rules/windows/windows_authentication_events_of_interest.yml
```

*(I can also run `sigma check rules/windows/` to check the directory together, and I will log the exact commands along with any outputs, notices, or warnings I see for each rule.)*

## Common YAML and Rule Pitfalls to Watch Out For

Going through Section 13.1 helped me map out five everyday mistakes that can trip up a rule early on:

### 1. Incorrect Indentation
YAML relies on consistent spaces—never tabs—to show nesting. If keys aren't aligned properly under their parent block, the structure breaks or changes meaning.

* **Incorrect:**
  ```yaml
  detection:
  selection:
  EventID: 4625
  ```
* **Correct:**
  ```yaml
  detection:
    selection:
      EventID: 4625
    condition: selection
  ```

### 2. Quotation Mark Inconsistency
Mixing quotation styles carelessly or leaving quotes mismatched can cause syntax errors or subtle type/string issues. I want to stay consistent, following the Sigma specification's recommendation to use **single quotes** for string values where practical and keeping types (like numbers vs. strings) intentional.

### 3. Missing `condition`
A Sigma `detection` block needs a `condition` to define how selection/filter blocks are evaluated. Omitting `condition` leaves the detection incomplete.

* **Incorrect:**
  ```yaml
  detection:
    selection:
      EventID: 4625
  ```
* **Correct:**
  ```yaml
  detection:
    selection:
      EventID: 4625
    condition: selection
  ```

### 4. Duplicate IDs
Every independent Sigma rule should have its **own unique UUID** (`id`). Reusing an existing rule ID or sharing one UUID across multiple independent rules causes collisions and breaks rule tracking. Generating a fresh UUIDv4 per rule avoids this.

### 5. Invalid Metadata
Metadata fields (`title`, `id`, `status`, `description`, `author`, `date`, `logsource`, `level`, etc.) have defined expectations in the Sigma specification (currently documenting version **2.1.0**). Using unsupported status/level values, malformed dates, or invalid field formats can cause validation failures or miscommunication.

## How This Applies in Real Work and Interviews

In SOC, detection engineering, and security engineering roles—including at larger or global tech teams—rules are typically managed like code in Git repositories with automated checks and peer review. Being able to explain **why** YAML parsing, Sigma schema validation, query conversion, search behavior, and positive/negative detection testing are separate steps shows real engineering rigor.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`

* The exact `sigma check` commands I ran and their outputs/warnings for Rules 1, 2, and 3.
* My distinction among the five quality controls: **YAML syntax**, **Sigma schema**, **conversion**, **search testing**, and **detection testing**.
* Examples of common YAML/rule pitfalls (**indentation**, **quotation mark consistency**, **missing `condition`**, **duplicate IDs**, and **invalid metadata**) and how I avoid them.

### What I Must Remember

* **Passing conversion ≠ full validation:** Conversion only checks translation to a target query language; I still need schema validation, search testing, and detection testing.
* **Indentation and `condition` matter:** Never mix tabs and spaces, and never omit `condition` inside `detection`.
* **Every independent rule needs its own unique UUID** and valid metadata aligned with the Sigma specification (v2.1.0).

## Official Reference Resources

* [Sigma Rule Specification (v2.1.0)](https://sigmahq.io/sigma-specification/specification/sigma-rules-specification.html)
* [Sigma CLI Documentation](https://sigmahq.io/docs/tools/sigma-cli.html)
* [SigmaHQ Rules Documentation](https://sigmahq.io/docs/basics/rules.html)