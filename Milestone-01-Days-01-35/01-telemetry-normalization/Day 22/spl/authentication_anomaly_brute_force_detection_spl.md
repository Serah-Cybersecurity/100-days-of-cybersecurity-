/*
================================================================================
QUERY TITLE      : Authentication Anomaly & Brute Force Detection
FILE NAME        : authentication_anomalies.SPL
AUTHOR           : Serah Kathini Mulwa
TARGET PLATFORM  : Splunk Enterprise / Splunk Cloud
TARGET INDEX     : cybersecurity_lab
SOURCETYPE       : _json
DATE CREATED     : 2026-11-08
STATUS           : Day 22 Lab / Portfolio Reference
================================================================================

OBJECTIVE & ANALYTICAL INTENT:
--------------------------------------------------------------------------------
This threat-hunting SPL query scans normalized security telemetry to detect
authentication failure patterns across originating source IPs and target hosts,
evaluating raw failure volume alongside distinct targeted user accounts within
the selected search window.

KEY FIELDS EVALUATED:
--------------------------------------------------------------------------------
- index                 : Scopes search to the isolated lab index (cybersecurity_lab).
- sourcetype            : Filters normalized JSON events (_json).
- event.action          : Identifies 'authentication_failure' outcomes.
- source.ip             : The originating IP address of the login attempt.
- user.name             : The targeted user identity / account name.
- host.name             : The target workstation, domain controller, or server.

ANALYTICAL INTERPRETATION & SOC WORKFLOW:
--------------------------------------------------------------------------------
1. Threshold Check     : Adjust the post-stats 'where' threshold to fit your
                         dataset (e.g., total_failures >= 2 for the 8-event
                         Day 22 lab sample, or total_failures > 3 for higher-
                         volume hunting).
2. Cardinality Analysis: Calculates distinct targeted accounts using dc(user.name).
  - Elevated failures + 1 account  = Focused single-account retries or targeted
                                     brute-force lead (verify context).
  - Elevated failures + N accounts = Broader multi-account activity or password
                                     spraying / credential stuffing lead.
3. False Positive Check: Low counts and dc(user.name)=1 can reflect ordinary
                         user typos, stale tokens, or synthetic test activity.
================================================================================
*/

index=cybersecurity_lab sourcetype="_json" event.action="authentication_failure"
| stats
    count AS total_failures,
    dc(user.name) AS distinct_targeted_accounts,
    values(user.name) AS targeted_account_list,
    earliest(@timestamp) AS first_observed_attempt,
    latest(@timestamp) AS last_observed_attempt
    BY source.ip, host.name
| where total_failures >= 2
| eval start_epoch = strptime(first_observed_attempt, "%Y-%m-%dT%H:%M:%S%z"),
       end_epoch = strptime(last_observed_attempt, "%Y-%m-%dT%H:%M:%S%z"),
       attack_duration_minutes = round((end_epoch - start_epoch) / 60, 2)
| sort - total_failures
| fields source.ip, host.name, total_failures, distinct_targeted_accounts, targeted_account_list, first_observed_attempt, last_observed_attempt, attack_duration_minutes