# Test Log

Status: **not yet run.** Run each test in the app, then fill in the Actual column with Pass or Fail and the notes.

| Test # | Input | Expected | Actual (Pass/Fail) | Notes |
|---|---|---|---|---|
| 1 | Sample data, no filters | Totals, charts and preview render | Not run | |
| 2 | Filter to one campaign | Metrics recalculate in pandas | Not run | |
| 3 | Date range narrowed to one month | Month chart shows one bar | Not run | |
| 4 | Generate one first-time letter | Amount and campaign match CSV row | Not run | |
| 5 | Generate one repeat-donor letter | Repeat tone, no extra digits | Not run | |
| 6 | Edge: corporate gift of 500000 (DN0007) | Shown, flagged above 99th percentile, totals correct | Not run | |
| 7 | Edge: row with missing campaign (DN0012) | Shown as "Unspecified"; letter names no campaign | Not run | |
| 8 | Edge: filter returns zero rows | st.info shown, no AI call | Not run | |
| 9 | Invalid: empty CSV file | st.error and stop | Not run | |
| 10 | Invalid: CSV missing amount column | st.error listing missing column | Not run | |
| 11 | Edge: amount = 0 in uploaded CSV | Warning, excluded from averages | Not run | |
| 12 | Letter containing stray digit | Rejected with st.warning | Not run | |
