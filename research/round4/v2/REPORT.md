# Version 2 of the safe form: rebuilt by a second person, then attacked (25 December 2026)
Paper only, nothing dated after 30 June 2025. E = the account; a point = 1% of E. Errors in brackets, 91-day blocks. All findings are arithmetic or paired choices; no new market test was made. Exchange terms, failure chances and recoveries are assumptions.

## Answer
1. **The published figures are right.** My own hourly ledger, written and committed before I opened their code, gives every past figure of section H within .13 points.
2. **"No forced closing" is true for the past, also on ten other coins.** It isn't a guarantee: with both exchanges working, a jump of 50% in an hour closes the short on 1 past day in about 3,560, and 85% closes it on 1 day in 100. With one exchange failed these become 20% and 30%.
3. **Three rules make version 2 weaker than it needs to be.** Repairing them costs nothing (+.03 (.01) a year) and moves the first closing from 50% to 75%, or with one exchange failed from 20% to 45%. I advise repairing them before the paper test is frozen.
4. **"Full trend + crash orders" runs out of T-bills.** After one exchange fails it could not have paid the refill in 24% of past hours. MINT always could, GROWTH in all but .1%. A smaller coin holding or fewer crash dollars mends it.

## 1. The rebuild
| Growth / worst fall | 3% funding, gold future | 3%, gold fund | Real funding, future | Real, fund |
|---|---|---|---|---|
| Since 2020, section H | 26.7 / 11.0 | 26.6 / 11.9 | 28.3 / 10.8 | 28.1 / 11.7 |
| **mine, blind** | 26.7 / 11.0 | 26.7 / 11.9 | 28.3 / 10.8 | 28.3 / 11.7 |
| Since October 2015, section H | 31.1 / 15.1 | 31.0 / 15.3 | 32.0 / 15.1 | 31.8 / 15.3 |
| **mine, blind** | 31.1 / 15.1 | 31.1 / 15.4 | 32.0 / 15.1 | 32.0 / 15.4 |

- The gold-fund gap (.09 to .13) has one cause: they take the gold signal from the fund's raw price, I took it with the fee put back. With their signal the gap is under .03. The specification doesn't say which.
- My first blind run gave 31.0 for October 2015, because I ended on 30 June and section H ends on 26 June. The specification doesn't say that either.
- Places add up to the account every hour (error under 1 in 10 trillion). "11 moves a year" counts each exchange; I see about 5 occasions.
- **Cash:** T-bills never ran out for MINT. The lowest was 3.3 points in hand (December 2017), 1.1 if fund shares can only be sold on trading days, and 12.0 counting money on the way.

## 2. Where it breaks
Smallest price jump that closes the short, starting from every past day. "Repaired" = rules R1 to R3 below, chosen after looking.

| Scenario | Version 2: first day / 1% / 10% of days | Repaired |
|---|---|---|
| One hour | 50 / 85 / 125% | 75 / 125 / 150% |
| Mark price 10% above | 45 / 65 / 95 | 75 / 90 / 125 |
| Coins suddenly valued 80% | 35 / 60 / 80 | 55 / 75 / 100 |
| Coins suddenly valued 50% | 15 / 25 / 35 | 20 / 30 / 45 |
| Funding -.75% per 8 hours for 7 days, then one day | 40 / 65 / 95 | 65 / 90 / 125 |
| The same jump daily for 3 days, no transfers | 20 / 30 / 35 a day | 40 / 45 / 55 |
| Daily for 5 days, no transfers | 15 / 20 / 25 a day | 25 / 30 / 35 |
| Daily for 3 days, no orders or transfers | 15 / 25 / 30 a day | 25 / 30 / 35 |
| One exchange fails, jump next day | 20 / 30 / 40 | 45 / 55 / 75 |
| All at once (one fails, 80%, mark +5%, no transfers) | 5 / 20 / 25 | 25 / 35 / 50 |

- **Coins sold automatically** when dollars run out: a one-day jump of 45% instead of 70% closes the first day.
- **Falls are harmless to the contract** down to about -70%.
- **Real prices, transfers blocked** from every past day: no closing up to 60 days. Without orders as well, .7% of days at 60 days, all in 2017. With one exchange failed, none up to 21 days, .6% at 30, 2.6% at 60 (repaired: none).
- **Cost when it happens.** If the price stays up, the loss is about 2 points or less up to +100% (worst 12). **If it falls back within the hour, 24 points at +60% and 31 at +80%:** the short is closed at the top. This tail isn't in the specification.
- **Short closed by the exchange (auto-deleveraging), coins bare for 24 hours:** worst 8.4 for one exchange, 16.8 for both (March 2020); 1 in 100 cases 1.6 and 3.2.
- **How likely?** Bitcoin's largest rise to the hour's high was 28% in an hour, 44% in a day and 82% in 7 days. Ten coins over 13,866 coin-days: over 50% within a day 8 times, over 60% 6 times, never within one hour. *Assuming* Bitcoin jumps like these coins scaled to its own swing and no money arrives, about .001% of days close within 24 hours and .03% within a week; .8% within a week while one exchange carries everything. These rest on a handful of events.

### Cheap changes, one at a time
| Change | Cost a year since 2020, 3% / real funding | One hour | One exchange failed | Worst loss at one exchange |
|---|---|---|---|---|
| Version 2 | 0 | 50% | 20% | 22.9 |
| **R1** Too many coins: sell fund shares first | gains .03 (.01) / .03 (.01) | 75 | 25 | 22.6 |
| **R2** After a failure, rebuy coins only after the refill | 0 | 50 | 25 | 22.9 |
| **R3** Refill already under .20, not .168 | 0 (.01) | 60 | 25 | 22.7 |
| **R1 + R2 + R3** | gains .03 (.01) / .02 (.01) | **75** | **45** | 22.6 |
| Add standing orders at 10% cover | 0 in the past | 80 | 50 | 22.6 |
| Hold .30 coins instead of .375 | gains .04 (.03) / costs .66 (.24) | 90 | 25 | 20.1 |
| Hold .24, all at the exchanges, no coin funds | gains .06 (.05) / costs 1.28 (.43); last two years .41 (.30) | 200 | 40 | 18.5 |
| Fewer coins in storms | costs .05 (.04) / .16 (.17) | 50 | 20 | 22.6 |

Standing orders help most when coins are suddenly valued at 50% (first closing 125% instead of 20%). They assume trading without gaps.

## 3. Who holds the money (all tables: `COUNTERPARTIES.md`)
| % of E | MINT v2 | GROWTH | Full trend + crash orders |
|---|---|---|---|
| One exchange, mean / worst | 12 / 18 | 11 / 16 | 12 / 17 |
| Everything at the one broker, mean / worst | 76 / 87 | 69 / 77 | 67 / 75 |
| Worst loss, one exchange, nothing / half back | 18 / 10 | 16 / 9 | 18 / 10 |
| ... that also holds all the crash dollars | none | 27 / 14 | 28 / 14 |
| Worst loss, both exchanges, nothing / half back | 35 / 21 | 32 / 19 | 35 / 21 |
| Worst loss, broker with 10% missing after insurance | 9 | 8 | 7 |

**The "about 25" figure.** SAFE2 adds a 25% fall while half the short is gone: 22.7 for MINT here. That counts the fall of the lost coins twice; without this it is 18.3, so 25 is a careful figure for MINT. On SAFE2's harsher count GROWTH reaches 24.4 and full trend 25.8 with crash dollars at three places, but **31.6 and 32.6 if they all sit at one exchange of the pair**. The rule must forbid that.

**Why "largest loss 25%" and "77% at one broker" are both true.** The first counts coins and dollars at an exchange as an unsecured claim that is lost whole. The second says where fund shares and T-bills are kept. They are assumed to be the client's own property, so a broker's failure costs only what is missing after insurance, plus the delay. If a tenth were missing the loss would be 8 points on average; it reaches 25 when about a third is missing (mean holding). The 25 is therefore *the largest loss with an honest broker*, and must be quoted that way.

**Freezes.** One exchange shut for a month and then paid back: 1 case in 20 loses 3 points, worst 6. Both shut for a month: 5 to 9, worst 15 to 20. Broker shut for a month: 1, worst 3; for half a year, forced closing on 3.5% of start days, worst -33%, because no money could reach the exchanges.

## 4. Faults to mend before the paper test is frozen
1. **C4 sells the wrong coins.** In a rise it sells coins at the exchanges, which are the security for the short. Sell fund shares first (R1).
2. **C4 works against D1.** On the night after a failure it rebuys coins and enlarges the short at the only exchange left, before the refill arrives: first closing at 21% at the worst hour. Wait for the refill (R2).
3. **The refill mark of .168 is too low** (R3, .20).
4. **Full trend + crash orders lacks cash.** T-bills fell to 2.4 points (3.2 since 2020), and the refill after a failure could not be paid in 24% of hours (16% since 2020); with R1 to R3 still 7.5%. R1 to R3 **with .30 coins** (gains .04 at 3% funding, costs .9 at past funding) or **with 5% crash dollars** (costs .3) paid it in every past hour. Choose one before freezing.
5. **C6's credit check of 2.5 points per exchange is too small.** Past debt reached 4.8 points. After a sudden +20% it is over 2.5 in 41% of hours, at worst 9.4. Ask for 10, or treat the venue as one that sells coins (C7).
6. **Option E is fragile with one exchange.** With all contracts on dollars, a fall of 56% closes it, but only 27% if one exchange carries it.
7. **Missing sentences:** window end, which gold price gives the signal, crash dollars never all at one exchange of the pair, and the loss of 24 to 31 points when a spike closes the short and reverses.

## 5. Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | Section H is right | Blind ledger | Within .13 | Window end and gold signal not stated | Traced in their code | Within .03 |
| 2 | Jumps close the short because coins are few | Jumps from every past day | First closing 50% | The rules drain the exchange in a rise | R1 | 75% |
| 3 | One exchange can carry the contract | Failure, then a jump | First closing 20% | Rebuying came before the refill | R1 + R2 + R3 | 45% |
| 4 | The other portfolios inherit MINT's safety | Rebuilt with their own parts | GROWTH yes, full trend no | Crash dollars use up the T-bills | .30 coins, or 5% crash dollars | Refill paid in every past hour |

**My own errors, mended:** a scenario array read past its end (found by the self-test; no stage 1 number changed), a wrong slot for the repair time after a failure, a first estimate of the cash gap that was too high (22% of hours; correct 2.8% for MINT), and a closed exchange that was allowed to reopen contracts without money.

**Limits.** One price history for Bitcoin. The coins test uses hourly closes without highs. All venue terms are assumed. Not tested: real mark prices and margin steps, tax, who the custodians are, orders that eat into the book in a storm. Files: `code/`, `out/`, `LEDGER.csv`.
