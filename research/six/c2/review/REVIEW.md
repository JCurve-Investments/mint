# Independent review, second cycle. 1 January 2027
Own code before reading the authors' (1 to 4); 5 rebuilt after seeing its output, 6 by reading only. No price from July 2025 on was read. bp before costs, errors in brackets.

## Main fault: hd.py is an hour wrong in about four weeks of every year from 2019
In the weeks when US and European summer time differ, the 17:00 pause, the 15:59 share close and the 14:28 oil settlement sit one hour early from spring 2019 to March 2025, correctly to 2018. So from 2019 `ts` is London wall time (repair: `inc/fixed1.py`). Development years are untouched. 10 of the 65 Fed meetings were read an hour off.
Gold also lacks about half its minutes from March to July 2023; three Fed exits use stale prices.
The repair comes after the results: it corrects figures, it cannot create a pass.

| Claim | As given | Mine, same clock | Clock repaired |
|---|---|---|---|
| 1 Gold 2004-09 | +.39 (4.43), 66 | +.68 (4.56), 64 | same |
| Gold to 2016 / 2017 on | +7.8 (2.1) / +5.6 (1.7) | same | same / **+6.8 (1.7)** |
| Silver 2009-25 | +13.1 (4.3) | +13.1 (4.4) | +14.1 (4.5) |
| 2 Fed to 2016 / after | +27.3 (9.3) / -.85 (7.2) | same | same / **+2.4 (7.6)** |
| 3 Oil to 2016 / after | +7.83 (1.84) / -3.71 (1.92) | +7.85 (1.83) / -3.71 (2.6) | same / **-2.7 (2.2 to 2.7)** |
| All indexes after 2016 | +.63 (.30) | authors' code | **+.90 (.42)** |
| Design 2, Sharpe after costs | .45, t 1.5 | authors' code | **.55, t 1.9** |
| 4 Learn, 29 markets | -.147 (.073) / -.088 (.048) | -.173 (.060) / -.087 (.047) | same / -.083 (.047) |
| 5 Bitcoin thirds | 3.1, 8.8, 12.1 | 3.1 (4.1), 8.8 (3.5), 12.1 (5.1) | not affected |

## Verdicts
**1. DEAD is right by the frozen rule, too strong as a finding.** The old file's clock is Central European until May 2011, so the test is right. But the error was 4.4, not the planned 3. A true 4 bp would be called DEAD one time in three and would pass one time in seven. Zero beats 6.6 by only 2.7 to 1. All years together: +5.4 (1.4) a trade, repaired +5.9 (1.4), 302 days. Shuffled signs over 41 clocks and 5 filters: luck 3%, repaired 1%; higher if other markets tried are counted. Say: "failed its test, not refuted".

**2. Confirmed: failed.** My first, blind form gave +20.6 (9.6) / -.5 (7.6); the exact match needed the authors' window. Oil likewise: blind +6.1 / -2.6, equal with their weighting.

**3. Confirmed: no income.** "Oil reversed" must not be said: without March to May 2020 it is -2.5 (1.5). The +1.23 and +.63 are all index markets, not US. Design 2 still fails (under two errors; rank 6 to 12 of 41 clocks), but its Sharpe mark is now met. Write "narrow miss", not "no better than being long".

**4. Rejection fair.** +.2 is excluded. The minus sign is no finding: without taking off each market's own mean I get +.02 (.06) and .00 (.06).

**5. Too kind.** Largest less smallest third is 9.0 (6.5), 1.4 errors. The plan's main forecast, that the last minutes' push is given back, was not seen (-.13 (.19)). Weekends, without such funds, gave more (-.90 (.44)). Say: "one of two signs points the right way, weakly; cause unknown".

**6. Code follows the frozen rule:** days, clocks, sign, summer time, error and verdict limits all match; no future knowledge. 4.2 (2.0) is right arithmetic, not a confirmation: the even weeks caused the look, so they lean high. CANNOT TELL stays, and 4.2 is under a 6 bp fee.

**Instrument changes confirmed:** udxusd and etxeur on 17 December 2018, grxeur on 15 June 2020 and back on 3 December 2023.

## To correct
Repair hd.py and rerun every 2017-2025 figure, marked "repaired after opening". Change the words. settle/PLAN.md no longer matches PLAN.sha: keep both versions.
