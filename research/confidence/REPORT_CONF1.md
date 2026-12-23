# CONF-1 result (23 Dec 2026): can news and volatility set MINT's confidence?
Rules: PREREG_CONF1.md with two amendments. Data to 30 June 2025. 23 tests with a p-value (the prereg says 24; the list has 23), Holm over all. **Nothing passes. No change to MINT.** Smallest p: D1b 0.0042, Holm 0.097.
| Test | Result | Verdict |
|---|---|---|
| A1 GDELT tone, Bitcoin (+) | link -0.063 (se .029), p .99 | fails; the negative sign isn't robust (0 with a 30-day baseline, 0 after 2020) |
| A2 GDELT tone, gold (+) | -0.003, p .53; next day +.068, p .0008 (shown only) | fails |
| A3 headline balance | +.035, p .15 | fails |
| A4 fresh, agreed, not priced | +.108, raw p .009, Holm .19 | **artefact**: +.117 on the 690 days with no such story, +.026 for the news value itself. 2024 not opened for it |
| A5 stale (-) | +.103, p .95 | fails |
| A6 word model | -.034, p .74 | fails |
| A7, A8 news volume, uncertainty words for next-day variance | -.004, -.010 QLIKE | fail |
| B2 / B4 / B5 Bitcoin | -0.7 (1.7) / -2.2 (1.7) / +1.3 (2.8) pts/yr | fail |
| B2 / B4 / B5 gold | -0.9 (.6) / -0.4 (.6) / -4.0 (1.3) | fail |
| B4 with headlines, Bitcoin 2020-23 | -1.1 (1.9), all neighbours negative | fails |
| Volatility sizing against fixed (shown) | Bitcoin +4.8 (2.7); gold -0.1 | keep |
| C1 warning cut (no p counted) | -0.8, worst fall unchanged | no |
| C2 before releases | Bitcoin -5.3, gold -2.1 | harmful; gold's loss is almost all cost |
| C3 Bitcoin/gold split by risk | -3.0 (3.0) | fails |
| D1a dips, old indexes 1986-2001 | Sharpe .37, p .13 | fails |
| D1b dips, 11 funds 2002-2025 | 3.0%/yr, Sharpe .53, p .0042; 1.6%/yr beyond shares (p .045); beats 98% of joint random timings; since 2018 1.4%/yr, p .22 | passes part D's own mark (Holm .021), misses the study's (.097): lead |
| D2 dips, 40 coins | .30, p .12 | fails |
| D4 VIX roll / D5 turn of month | .30, p .16 / .22, p .11 | fail |
| F fund dips added to the best system | +0.3 (.6) since 2020, +0.5 (.4) since Oct 2014 at 30% | no proven gain |
| F hopeful version, chosen after the results | +1.1 (1.4) since 2018 | not validated |
Power: planted news with a true link of .05 or .10 is never found, .20 half the time, .30 92% (12 series each, raw p < .05 only). "No gain found" is not "news has no value".
## Faults found by the reviewer and corrected
Fund-dip profit was booked a day late (share beta .04 became .13, extra 2.6 became 1.6%/yr). "Without the trend condition" had tested a condition that is never true. Random up-trend holds were drawn separately per fund (100% became 98%). The gold model's training gap was a few days short. GDELT gaps used the next value. Headline z-scores counted rows, not days. Story matching was loose. The dip tracker would have crashed on its first scheduled run and could have saved a stale session.
The reviewer read parth.py but did not see its final results, and did not re-check the corrections.
## Speed prototype
watch/watcher.py: Deribit stream delay 0.16 s (p90 0.25), eight feeds at 0.2-0.7 s each, sorting under 1 ms. Interim figures from about 35 minutes of the live run: relevant stories first seen after 19 min (Bitcoin, n 19), 10 min (gold, n 9). The delay is Google News listing stories late. No price alarm fired. mining.com, FXStreet and CNBC refuse cloud addresses.
## Forward
dips_forward/: FWD-DIPS, daily at 00:06 UTC from 24 Dec 2026, verdict 24 Dec 2028.
