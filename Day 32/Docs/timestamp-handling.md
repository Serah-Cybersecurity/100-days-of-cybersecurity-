# Timestamp Handling Rules

1. **Require Timezone Offsets:** `parse_utc_timestamp()` accepts `Z` and explicit `+HH:MM` / `-HH:MM` offsets and converts them to UTC. Naive timestamps without an offset are rejected/quarantined because their timezone cannot be safely guessed.
2. **Preserve Original Values:** `event_time_original` and `ingestion_time_original` remain untouched alongside `event_time_utc` and `ingestion_time_utc`.
3. **Separate Event Time from Ingestion Time:** Delayed ingestion (`ingestion_time` later than `event_time`) is retained explicitly so late-arriving records are not misread as occurring when collected.
4. **Sort Chronologically Without Losing Context:** Timelines order by normalised `event_time_utc` while keeping original timestamps, source IDs, and correlation links attached.
