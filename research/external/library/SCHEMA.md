# Point-in-time library: one row, one value, one public time (version 1)
The library answers one question: **what was known at time t?** All times are UTC.

| Column | Meaning |
|---|---|
| series_id | Short name, `source.series`, for example `alfred.CPIAUCSL`. |
| event_time | The START of the period the value describes (month, day, bar), or the meeting time. It is never used to decide what was known. |
| release_time_utc | When the source made the value public. |
| available_time_utc | Release time plus the documented delay. **This alone decides what was known.** Never before release_time_utc. For a day-only stamp it is the end of that day in the source's own time zone. |
| value | Number. Empty for text rows. |
| unit | Unit, for example `index`, `pct_mom`, `thousand`, `probability`, `USD`. |
| vintage | Which version of the value, normally the release date `YYYY-MM-DD`. A revision is a new row, never an overwrite. |
| kind | `actual`, `forecast`, `text`, `flow` or `quote`. |
| source | Publisher. |
| source_url | The address it was fetched from, without any key. |
| stamp_quality | `exact` (time of day printed by the source or machine recorded), `scheduled` (known date, official fixed hour), `day_only`, `inferred` (worked out by us; say how in the catalogue). |
| retrieved_at | When we fetched it. |
| sha256 | Hash of the raw file, or of the clean text for text rows. |

Rules
1. The key is series_id + event_time + vintage + release_time_utc. Duplicates are refused.
2. Bars: event_time is the bar's start and release_time_utc is no earlier than its CLOSE.
3. A forecast needs a stamp from before the release it forecasts; otherwise mark it "not usable as expectation" in the catalogue.
4. Default cut: `write` and `load` refuse (raise) any row released from 1 July 2025; `load(..., late="drop")` removes them instead. `as_of(t)` refuses t after the cut.
5. Files are parquet, kept outside the repo in /tmp/ext/<team>/ unless the licence allows a small derived table.
6. Extra columns are allowed after these thirteen. Keep them few.

Use: `from pit import make, write, load, as_of`; `as_of(df, "2024-03-12T12:29Z")` gives the newest known version of each value, `latest_only=False` gives every version known.
