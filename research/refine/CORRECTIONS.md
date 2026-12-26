# Corrected figures

Quote only from `audit/out/quote.json` and `REPORT.md`. The team reports below keep their first figures as a record.

| Report | First figure | Use instead | Found by |
|---|---|---|---|
| cost, alloc, safe | saving about 1.2 to 1.4 a year, "15%" or 15.4 planned | past +1.2; plan on +.4 to +.5, about 14.5 | reviews A, C |
| falls | planned ten-year fall of MINT 26 | 22 (14 to 39) | review B |
| alloc | planned fall 18 / 21 | 19 / 22 | final |
| alloc | planned return at falls of 1 / 5 / 10%: 4.3 / 7.7 / 10.6 | 3.9 / 7.4 / 11.0 | review B, final |
| alloc | yearly returns of the candidates | `final/out/candidates.csv` (gold priced as the fund) | final |
| decide | brake lock-out 3.9% of trend time; repair it in future versions | .95%; do not repair the 200-day version | reviews A, B |
| decide | `out/validity.json` | stale run, ignore | coordinator |
| safe | one exchange fails: 16 to 17 | version 1 21; version 2 22.6 to 24.4, plan on 25 | review C, safe2 |
| safe | no forced closing | false for version 1; true in the past for version 2 (`safe2/SPEC_V2.md`) | review C, safe2 |
| cost, safe, alloc | MINT's past fall 11.0 to 11.2 | 12.5 original, 11.9 refined (gold fund, not future) | audit |
| final | low-funding rule on Bitcoin -.16 | not rebuilt; -.26 (.13) inside version 2 | audit, safe2 |
