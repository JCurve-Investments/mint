# FAULTS: can a failure still spoil the forward paper tests? 26 December 2026
**Answer.** The four programs run clean together, and most planted faults are refused, waited out or marked. **None of what is left is likely to give a false profit, but four things should be decided before 1 January 2027,** because the repair changes a file that is frozen for the first scored day: a refusing source can end FWD-REFINED for good although its rules promise the opposite (M1); FWD-REFINED and FWD-MIX do not count days on which Best MINT missed a Bitcoin decision (M2); FWD-MIX stops for good if FWD-V1's branch disappears after its end (M3); and FWD-V1 and FWD-LONG200, on which both depend, have no way out when a source dies or Coinbase has no trade for a whole 6-hour block (M1u, M4).

**How.** Unchanged copies of the four programs and of the daily check, invented prices, faked web, git and clock. FWD-V1 and FWD-LONG200 wrote real chained logs, the other two read them; a run with a fault was compared with the same run without. Nothing went to the network and no result of a running test was read. Sizes come from one invented market: read them as orders of size.

## 1. Faults that matter
| | Where | What happens today | Size | Seen by the daily check | Repair | When |
|---|---|---|---|---|---|---|
| **M1** | REFINED | Kraken's price page or Yahoo's T-bill page refuses for good (403, 404, 451, 503): waits for ever. After 3 days only an *empty* answer is bridged | record ends | after 4 days | patch | **before 1 Jan** |
| **M1u** | FWD-V1, LONG200 | funding, T-bill or gold page gone: no daily result, all four records stop | all end | after 4 days | written rule | **before 1 Jan** |
| **M4** | FWD-V1, LONG200 | no Coinbase trade in a 6-hour block: both break off every day after | all end | after 4 days | written rule, tested | **before 1 Jan** |
| **M2** | REFINED, MIX | a missed 00, 12 or 18 UTC decision leaves no mark in FWD-V1's daily row, so such days never count toward the 5% that voids a verdict | up to 1.1 points a book for each 10% that Bitcoin moves, only in MIX's comparison | the missed run, not the count | 2 patches | **before 1 Jan** |
| **M3** | MIX | FWD-V1's branch deleted or moved: stops, although the same rule is in FWD-LONG200 | record ends | after 4 days | patch, or keep the branch until 2030 | **before 1 Jan** |
| **M6** | REFINED's task | a Python error prints no STOP, so the task stays silent | none | after 4 days | patch, or one sentence in the task | before 1 Jan |
| M5 | all | a wrong price from the source is kept for good. REFINED says so if Coinbase and Kraken differ by 3%, but saves it; not-a-number passes in silence | x1.3 at midnight: 12 points for a day, 1.2 lasting; x10: over 800 | no | patches for REFINED and MIX; FWD-V1 only watched (M8) | with M1 |
| M7 | MIX | a fund close wrong by over 40% is taken without a remark after 5 days | x10: 229 points for a day, false STOP MARK for good | no | patch | with M1 |
| M9 | REFINED | one false hourly high at Kraken, x2.5 or more while the short is full: a forced closing told as real | -57 to -75 points for good | no | patch (a remark) | with M1 |
| M8 | daily check | does not look at FWD-V1's and LONG200's result rows or price files | none itself | - | patch, not a frozen test | soon |

M10 to M14 and N1 are small; all 58 cases are in `FAULTS.csv`.

**How likely?** Before July 2025 Coinbase and Binance hourly closes never stood more than 6% apart (57,000 hours since 2019; over 3% in 15), so M5 is rare; archives may be cleaner than live answers. A 6-hour hole came once from 2016 on (10 August 2018, 15 hours), never since 2020. How often a free page moves within three years I can't measure; for M1 and M1u it is the main risk.

## 2. The owner's rules
| Rule | Finding |
|---|---|
| Decision before outcome | FWD-V1 and LONG200: yes; the real rows reached GitHub within the hour (times only). **REFINED's coin corrections and CORE's and SPREAD's own trades are worked out the next day by the frozen program from hourly prices.** They can't be bent, but they are not recorded beforehand; say so in reports |
| Same day, same money | yes: $10,000 at 00:00 UTC on 1 January for all, whatever FWD-V1 did since 23 December |
| "All starting in cash" (MIX) | not exact (N1): Best MINT, GROWTH and the 60% account carry in what the two tests hold that night. On 26 December that was nothing, and the two tests' positions were equal. Fund accounts buy on 4 January |
| Costs alike | same Bitcoin fee and real quote in REFINED and Best MINT; other rates differ on purpose and are written in the rules; every row shows its cost |
| Past and new days apart | yes, first scored day 1 January; earlier prices only as warm-up |
| Invalid days and verdicts | the 5% rule and the altered-record stop work; hole: M2 |
| Looks | early look refused, a second one gives the same answer. MIX's task should copy REFINED's wording ("on which all days of the year before are saved"), or a look may be asked for a day too soon and not again (M14) |

**The seven faults of Round IV in `refined.py`.** Two are repaired there and work: fund shares are sold first (1), refill under 20 (3). Five do not belong to this account, so there is nothing to test but their absence: waiting after a failed exchange (2), cash of full trend + crash orders (4), option E (6), crash dollars (7, wording), and the credit limit (5): **debt at an exchange is charged T-bills + 5% but never limited or flagged.** The rules that were there before also work: no coins on credit, reopening after a forced closing (over a long weekend the contract can stay closed for days; it is told).

## 3. What I propose
1. **Refreeze REFINED and MIX once more before 1 January 00:00 UTC** with `patches/REF_all.patch` and `MIX_all.patch` (or only M1, M2, M3, M6), then renew the daily check's fingerprints. In a clean run every row stays identical. `refined.py` refuses to freeze from 1 January on. One change of behaviour: when Coinbase and Kraken differ by over 3%, the day now waits up to 3 days. RULES.md of both needs a sentence for each. Leaving them as they are is defensible too: then M1 and M3 need rule 2 as well, and M2 must be counted by hand before a look.
2. **Write one rescue rule now,** before anybody knows whom it helps: *if a source is dead for 7 days, a copy of the program under a new name goes on with a named second source, from the first missing day, every such day marked. If Coinbase has no price at a 6-hour mark, the last trade before it is entered once in both `data/btc_6h.json` files, and the row is named in the report.* The second half was tried: all four records go on and no frozen file is touched.
3. Apply `CHECK_M8_watch_upstream.patch` to the daily check. It sees jumps of over 25% (Bitcoin) and 10% (gold), not smaller errors.

## 4. Cycles
| Weakness | Why | Deeper why | Correction | Result | Status |
|---|---|---|---|---|---|
| record can end (M1, M3, M4) | an answer that refuses is treated as "come back later" | earlier fault tests planted empty answers, not refusals | go on after 3 or 7 days with a remark | passes, clean run unchanged | operational improvement |
| days not counted (M2) | only the `void` mark is read | FWD-V1 counts missed decisions in its status, not in the row | look at the decisions themselves | passes | operational improvement |
| wrong price kept (M5, M7, M9) | "first value stays" protects against revised history | the same rule protects a wrong first value | 3 days to put it right, remark | passes; FWD-V1 stays open | risk improvement only |

## 5. The tests
`MINT_FWD=/tmp/fw python3 -B -m pytest -q -p no:cacheprovider research/engineer/faults/tests` : 90 tests, about 90 seconds, offline. 67 pass, 23 are marked as present faults (strict: if one is repaired, the suite says so). `MINT_PATCHED=<folder of the same shape with patched files>` lays repairs over the copies: 80 pass, 10 stay open (FWD-V1, LONG200, wording, M11 to M13).

**Limits.** One invented market; the record job was only fed to MIX, not attacked; real answers of the sources were not looked at; the tasks' own behaviour (an agent that reads the prompt) can't be tested here. The first live day of REFINED and MIX is still untried: read the first runs of 2 to 5 January by hand. In my own harness a held lock first hid the reason for two faults; it was mended and every marked fault was checked for the right reason.
