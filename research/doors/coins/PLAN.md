# COINS: is old Bitcoin that moves really sold? Plan written 2 January 2027, 05:30 UTC, before any link with price was computed from these data
**Question (AP):** do movements of long-dormant Bitcoin say something about later prices, once real selling is told apart from harmless wallet transfers, and is it worth anything after costs?
**New against T5 and its review:** T5 used daily totals of old coins spent (Open Bitcoin Metrics), where a custody move counts like a sale. Here the whole public chain (2009 to 30 June 2025, every output and input of 1 BTC or more) is read and each old coin is followed after it moves. Exchange flows used before (CoinMetrics) are labels rewritten later; mine use only what was visible that day.
**Seen before:** T5's total on all years to June 2025. The split was never seen. So the best word for anything here is "promising".
## Definitions, all knowable at the end of the day named
- Old: a coin spent at age 365 days or more. Long-dormant: 3 years or more (also shown 1-2, 2-5, 5+).
- Busy address on day A: received 20 or more outputs a day on at least 3 of the 30 days BEFORE A. (Exchanges, brokers, pools, payment firms. No name lists, so no later knowledge.)
- Service transaction: 20 or more inputs or 20 or more outputs.
- **SOLD (S), day A:** old value whose new output goes to a busy address on A, or whose new output, made on A-2 to A, is spent on A into a busy address or in a service transaction. Value back to one of the input addresses is taken out first. This is "arrives where coins are sold", not proof of sale.
- **SLEPT (H), day A:** old value moved on day A-7 to an address that was not busy and not an input address, where the new output is still unspent at the end of A. Harmless transfer as far as anyone can see.
- REST: all else (self-change, service payouts, passed on to unknown).
- Shares of a transaction: each output carries old value in proportion to the old share of the inputs.
## Check of the sorting, no prices used
Totals against Open Bitcoin Metrics (>= 365 days); known events must fall on the right side: Coinbase moving its own storage December 2018 (H), stolen Bitfinex coins 1 February 2022 (H), Mt. Gox 28 May 2024 (H). S against CoinMetrics exchange inflow (rank link). If the events fall wrong, the definition may be repaired BEFORE any price is read, and the repair is written down.
## Tests. Same form as T5: log of 7-day sum over supply, less 365-day mean, over 365-day swing, cut at 3, one full day late; rank link with the next 5 days after the 30-day move and young coins; error from 400 time shifts of 60+ days. Choosing part 2013-18, late part 2019 to June 2025, opened once.
- **C1 main:** link of S after H (H and REST held equal). Two-sided. If sellers' pressure matters: minus (price still to fall) or plus (T5's reading: selling slows a rise that goes on).
- **C2 main:** link of H after S. If old coins carry news about owners, H should be about zero; if H carries the link, the story of T5 is dead.
- **C3 main:** long-dormant S (3 years or more), next 5 days. Shown: 1, 20 days, ages.
- **C4 main, worth:** T5's small book (5-day mean of clip(z/2,-1,1), 40% swing target, at most 1, 5 bp a side, .01% a day) with the sign found in 2013-18 on the best of S or H; a quarter of the swing beside fused MINT at equal swing, 2019 to June 2025; costs doubled; also at equal worst fall. Mark: +.5 point a year above two errors.
Holm over 4. Expected error .035 to .045: a link of .09 to .11 is seen nine times in ten at .035, a link of .05 is not.
## After a failure
Cause, root, one second design, written here before it is run.
## Repair of the sorting, 05:55 UTC, before any price was read
Totals agree with Open Bitcoin Metrics (daily rank link .997 to .999, 94 to 98% of the value). Bitfinex coins fall in H, right. Coinbase's own storage move of December 2018 fell in S, wrong: it gathered its own coins in transactions of 20+ inputs. Repair: a service transaction counts as SOLD only if less than half of its value comes from old coins that just moved, so the coins are pooled with other people's coins; otherwise only the part going to busy addresses counts. Mt. Gox 28 May 2024 falls in REST (the coins hopped once more within a week), not in S: accepted, REST is "unclear", not "sold".

## After the choosing part, before the late part (06:05 UTC)
T5 rebuilt from my own chain pass: +.113 (.047). C1 +.031 (.046), C2 +.057 (.043), C3 +.008 (.060): no sign of a special role for sold coins. C4 uses S (+.080 (.047) alone), sign plus. Late part opened now, unchanged.

## Result of the first design and its cause (06:20 UTC)
Late part: T5 rebuilt +.101 (.037). C1 -.010 (.041), C2 -.001 (.036), C3 +.047 (.042); C4 with S: whole MINT -1.18 (1.25). None passes. The link sits in REST (+.088 (.040)): coins that moved on at once to places I could not name.
**Cause:** only 7% of old value is seen to reach a busy address. Large firms give every customer a fresh address, so most real deliveries stay in REST. **Root:** I judged single addresses; owners hold thousands. **Second design, by owner instead of by address (written before it is built):** addresses spent together in one transaction belong to one owner (standard rule); owners are built up day by day, only from the past. Service = an owner with 1,000 or more addresses by the end of that day, or a busy address.
- **I:** old coins leaving a service (the firm moves its own or its customers' store). Harmless for the question "do holders sell".
- **P:** old coins leaving a small owner and reaching a service within 2 days, at most two steps; dated on arrival. Genuine delivery for sale, as far as anyone can see.
- **Q:** old coins leaving a small owner and not reaching a service within 2 days; dated 2 days later. Value back to the same owner is left out of all three (shown as self).
Check without prices: Coinbase December 2018 must be I or self; P must link with exchange inflow more than Q does. Repair allowed only before prices.
**C5 main:** link of P after I and Q. **C6 main:** link of I after P and Q. **C7 main, worth:** book as C4 on P, sign plus if 2013-18 is plus, else minus. Same split; Holm now over 7. Shown: P, Q, I alone; coins of 3 years or more; the three summed as shares.

## Check of the second sorting (07:40 UTC, no prices). All known events fall outside P, right. P's weekly link with exchange inflow .46 and .48, Q's .24 and .22. I is only .7% of old value: firms' stores do not show as one owner until they move, so Coinbase 2018 sits in Q ("not delivered for sale"). C6 therefore is a weak test; kept and said. No repair. One extra shown test, written now: P's two-day arrival against the NEXT day's exchange-hours move is not run; horizons 1, 5, 20 only.
