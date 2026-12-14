# Converting Sigma Rules into Splunk SPL and Handling Field Mappings

## Connecting Detection Logic to Splunk Search

Writing a Sigma rule and validating its structure is only part of the picture—eventually, that logic has to become a search query that Splunk can actually run. In Part 14, I worked on bridging my Sigma rules with Splunk Search Processing Language (SPL) so I can connect what I built in Day 23 with my Splunk work and log data.

Here is the full workflow I followed:

```text
Sigma YAML
    |
    v
Sigma CLI
    |
    v
pySigma
    |
    v
Splunk Backend
    |
    v
Generated SPL
    |
    v
Splunk Search
    |
    v
Testing and Analysis
```

Seeing each step in sequence makes it clear what each layer does: Sigma YAML holds the portable rule, `sigma` (Sigma CLI) takes my command-line instructions, `pySigma` processes the rule and pipeline rules, and the Splunk backend (`pysigma-backend-splunk`) produces SPL that I can inspect, run in Splunk, and test against data.

## Inspecting Conversion Options, Targets, and Pipelines

Before converting anything, I checked the CLI options and listed the installed targets and pipelines inside my `.venv` environment:

```bash
sigma convert --help
sigma list targets
sigma list pipelines
```

That inspection showed me a key detail right away: `splunk` (and `splunk_spl2`) requires a processing pipeline (`Processing Pipeline Required: Yes`), and the available pipelines in my setup included `splunk_windows`, `splunk_sysmon_acceleration`, and `splunk_cim`.

When I ran `sigma convert --target splunk rules/windows/windows_failed_logon_event.yml` *without* a pipeline first, it returned an error telling me a processing pipeline was required by the backend and pointing me to `sigma list pipelines splunk` (or `--without-pipeline` if intentionally bypassing pipelines).

## Converting Rule 1 and Saving the SPL

Once I passed `--pipeline splunk_windows`, the conversion worked and produced:

```spl
source="WinEventLog:Security" EventCode=4625
```

Then I created `converted/splunk`, redirected the conversion output into `converted/splunk/windows_failed_logon_event.spl`, and verified the file contents and size:

```bash
mkdir -p converted/splunk
sigma convert \
  --target splunk \
  --pipeline splunk_windows \
  rules/windows/windows_failed_logon_event.yml \
  > converted/splunk/windows_failed_logon_event.spl

cat converted/splunk/windows_failed_logon_event.spl
ls -lh converted/splunk/windows_failed_logon_event.spl
```

The saved file (`converted/splunk/windows_failed_logon_event.spl`) contained:

```spl
source="WinEventLog:Security" EventCode=4625
```

I also want to keep in mind that not every rule can blindly use `splunk_windows`, and pipeline names or behaviors can vary across versions, rules, and data models—so I shouldn't treat a single pipeline flag as a one-size-fits-all assumption.

## Field-Mapping Pitfalls: `EventID` vs. `event.code` and Logsource Scoping

One of the most practical lessons in this part is **field mapping**. A detection rule can be completely sound logically and still return zero results—or miss events—if the field names in the query don't match how events are actually structured in the target dataset.

For instance:
* A Windows event source or raw Windows log might use `EventID` (or `EventCode` in Splunk Windows logs).
* Another dataset or normalized schema might use `event.code`.

Those field names are not automatically interchangeable. A pipeline only transforms field names or adds log source filters like `source="WinEventLog:Security"` when explicit mappings and transformations are defined for that rule's `logsource` (`product: windows`, `service: security`) and target backend. That's why I need to know my data model, check real or sample events in Splunk, and document my field mappings clearly.

## Six-Step Checklist When Conversion Fails

Whenever `sigma convert` fails or doesn't behave as expected, I can walk through these six steps:

1. **Inspect the error:** Read the exact error message or CLI output carefully to see what failed.
2. **Check whether the backend is installed:** Confirm `pysigma-backend-splunk` is installed in the active virtual environment and shows up in `sigma list targets`.
3. **Check available pipelines:** Run `sigma list pipelines` (or `sigma list pipelines splunk`) to verify exact pipeline names and requirements.
4. **Check the rule's `logsource`:** Confirm `product`, `service`, or `category` match what the rule and pipeline expect.
5. **Check whether the rule uses unsupported features:** Look for modifiers, field constructs, or features that might need a different pipeline, backend version, or option.
6. **Consult the backend documentation:** Check the official `pySigma-backend-splunk` and Sigma processing pipeline documentation for exact details.

## How This Applies in Real Work and Interviews

In SOC, detection engineering, and security engineering roles—including at larger or global tech teams—portability and schema awareness matter a lot. Explaining why a rule needs a pipeline, how `splunk_windows` scoped `source` and mapped `EventID` to `EventCode`, and why a logically valid rule can still fail when field names like `EventID` and `event.code` don't line up with the data model shows real hands-on engineering awareness.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`

* The conversion workflow from **Sigma YAML → Sigma CLI → pySigma → Splunk Backend → Generated SPL → Splunk Search → Testing and Analysis**.
* The exact `sigma convert --help`, target/pipeline inspection, conversion, and output save commands (`converted/splunk/windows_failed_logon_event.spl`) I ran, along with the generated SPL contents (`source="WinEventLog:Security" EventCode=4625`).
* My field-mapping notes (such as `EventID` vs. `event.code` and how pipelines affect field names and logsource scoping) and my 6-step troubleshooting checklist when conversion fails.

### What I Must Remember

* **Never assume pipeline names or behavior are identical across versions/rules:** Always inspect available pipelines and verify what your backend supports.
* **Field names are not magically interchangeable:** `event.code` and `EventID` depend on data models and explicit pipeline mappings—verify against actual data.
* **Logically valid rule ≠ working query on every dataset:** Always inspect generated SPL and test against real/sample data.

## Reference Resources

* [Sigma Getting Started Guide](https://sigmahq.io/docs/guide/getting-started.html)
* [Sigma Processing Pipelines Documentation](https://sigmahq.io/docs/digging-deeper/pipelines.html)
* [SigmaHQ `pySigma-backend-splunk` on GitHub](https://github.com/SigmaHQ/pySigma-backend-splunk)
* [`pysigma-backend-splunk` on PyPI](https://pypi.org/project/pysigma-backend-splunk/)