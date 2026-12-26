# Sentences to add to the two RULES.md, written 26 December 2026, before any scored day
They describe `REF_final.patch` and `MIX_final.patch`. Add them word for word; nothing else in either file changes. Do not add them without the patches.

## A. FWD-REFINED, end of "Sources and time"
> **Added before the first day (repairs of 26 December 2026).** A source that refuses, or whose answer can't be read, counts as silent. If the T-bill rate is silent on a day that is 3 days old, the last saved rate is kept, with a remark. If Coinbase and Kraken are over 3% apart at any hour of a day, that day and all later ones wait until it is 3 days old; the program says so with TELL. Then the prices the sources give at that run are saved, with a remark. A day on which Best MINT logged no decision at 00, 06, 12 or 18 UTC gets a remark. An hour whose highest price is over 25% above, or lowest over 25% below, both its ends gets a remark and is told; the price itself is used unchanged, so a forced closing it causes stands. A price that is empty, zero, negative or not a number is a missing price. All these remarks count toward the 5%.

## B. FWD-MIX, end of "Sources and time"
> **Added before the first day (repairs of 26 December 2026); where these differ from the lines above, these hold.**
> - FWD-V1 is also silent when its branch or files can't be read.
> - A day on which the account that is read logged no Bitcoin decision at 00, 06, 12 or 18 UTC is marked as missing and counts toward the 5%, whatever the test's own daily row says.
> - A Coinbase hourly price that is over 25% away from both the hour before and the hour after is replaced by the price of the hour before, with a remark that counts. A price that is zero, negative or not a number is a missing price.
> - An hour without a Coinbase trade keeps the last trade before it, at most 6 hours old. If that is not enough, the mark waits until it is 3 days old and then takes the last trade of the 48 hours before it, with a remark that counts.
> - A fund close still over 40% away from the last one without a split after five days is taken, with a remark. It counts, except for SHRIX.
> - "All starting in cash" holds for the accounts with own positions. Best MINT, MINT + 200-day, GROWTH and the 60% account start with $10,000 in whatever the two running tests hold at 00:00 UTC on 1 January 2027, without a cost for entering it.

## C. Both files, new section "Rescue rule"
> **Rescue rule, fixed on 26 December 2026, before anybody knows whom it helps.** It applies to FWD-V1, FWD-LONG200, FWD-REFINED and FWD-MIX. It must be used whenever its condition is met and never otherwise; nobody may look at a result to decide.
>
> **1. Coinbase hole.** Condition: Coinbase's hourly candles show no trade in a whole 6-hour block (00-06, 06-12, 12-18 or 18-24 UTC), later hours have trades, and this is still so 24 hours after the first later trade. Then for each missing 6-hour mark the close of the last hourly Coinbase candle that ended at or before the mark is entered, once, in `data/btc_6h.json` of FWD-V1 and of FWD-LONG200, the same number in both, in one commit each that names mark, price and candle. Only missing marks may be added; no saved price changes, and no missed decision is added later, so the day counts as missing. If that candle ended more than 48 hours before the mark, rule 2 applies.
>
> **2. Dead source.** Condition: a program can't finish a day because one source has given it no usable answer in any scheduled run for 7 days in a row. Then the substitute in this list is used, and no other:
>
> | Dead | Substitute |
> |---|---|
> | T-bills at Yahoo (^IRX) | FRED DTB3, the newest rate up to that day |
> | T-bills at FRED (DTB3) | Yahoo ^IRX, the newest close up to that day |
> | Kraken funding, in FWD-V1 and FWD-LONG200 | zero, the day marked void, as those programs already do for an empty answer |
> | Coinbase prices or quotes | Kraken Futures mark price of PF_XBTUSD, hourly close, also as the quote |
> | Gold or fund closes at Yahoo; the log of FWD-LONG200 | none: the record ends with its last complete day and gets no verdict from later looks |
>
> A copy of the program with "-R" added to its name, on a new branch, starts from a copy of the whole log and goes on with the first missing day. Only the dead source is changed. The old log is closed and stays as it is. Programs that read a rescued test go on as "-R" copies in the same way, changed only in which branch and rules mark they read. The copy is frozen and pushed within 14 days after the condition is met; otherwise the record ends. Missed decisions are not made up; positions stay as last logged. The old source is not used again, even if it returns. Old and new days are one record with the same looks, pass marks and end.
>
> **3. Counting.** Every day that uses a substitute gets a remark. It counts toward the 5%, except a T-bill rate from the other of the two sources above. So a source that stays dead usually means: the record is shown, but there is no verdict.

## D. Order of work, all before 1 January 2027, 00:00 UTC
1. Apply the two patches, add A and C to FWD-REFINED, B and C to FWD-MIX. Run `test_mix.py`.
2. `refined.py freeze`. For MIX, first move `log/frozen.json` to `original/` (the program otherwise says "already frozen"), then `mix.py freeze`. **`mix.py` does not refuse a late freeze: check the date yourself.** Push both.
3. Apply `CHECK_final.patch` to the daily check, then `daily_check.py freeze`, or it reports "Rule files changed".
FWD-V1's and FWD-LONG200's own rule files stay untouched: they are running, and a change stops them. Rule C reaches them from here.
