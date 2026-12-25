# Forward paper record of the bids: design (25 December 2026)
**Program:** `live/record.py` (standard library, public GET calls, no login; it holds no code that could send an order). The coordinator freezes it and schedules it hourly, best at minute 35 to 50. **Nothing it writes may be used to change rules N or R3 or any research number.**

## What an hourly job can and cannot record
The public tape gives every trade with a time stamp afterwards, so fills can be counted exactly even an hour late. Prices, results and the book for 100 contracts a call are public too. **Order books exist only at the moment of the run.** So the queue in front of us is known when the bid is written, 10 to 25 minutes before the hour, not at the moment of a fill. With `--poll 50` the program stays and reads the books of all rule N bids once a minute: that adds the queue at the start of the hour, how long a book stays empty down to our price, and how fast it refills. It still cannot show whether takers would act the same with our bid there; only real orders can.

## Rules
| | Rule N | Rule R3 |
|---|---|---|
| Contracts | a day in the name, classes Financials, Coins, Commodities and combination contracts left out; last hour ends 18:00 UTC of the named day | all traded contracts outside the same classes |
| Sample | fixed quarter of events (SHA-256 of the event name) | fixed 1/32 of events, inside that quarter |
| Bid | for NO, 40 cents under the lower of (100 - median of the last five traded minutes, 100 - last price), one full clock hour | 2 cents on each side, from the hour after the first run that sees a trade, until filled or closed |
| Size | 100 contracts; also counted at 1,000 | 100 |

Two departures from the frozen rule N, forced by the hourly job and tested on the old tape: minutes instead of single orders, and prices 10 to 25 minutes old. On the June 2025 tape at 15 minutes: +15.0 cents (2.3) and by size +4.9 (2.8) in the 12 weeks, against +16.0 and +6.1 for the frozen form (`out/minute_variant.json`).

## One run
1. List open contracts, bring prices up to now by one-minute bars. 2. Compute the bids for the next full hour, read their books, **write the file before the hour starts** (a file written too late marks itself void and is never scored). 3. Score every finished hour not yet scored. 4. Look up results. 5. Read the trade numbers of old fills again after 1 and 7 days.
Files are written once; `chain.jsonl` links each by SHA-256 to the one before; the commit time is the outside proof. A second run in the same hour writes no second set of bids. After missed runs those hours simply have no bids; hours already written are scored later from the tape. `state.json.gz` is only a cache.

## Fields
- **Orders** (`*.bids`): contract `t`, bid `b`, fair `f`, last `l` and its age in minutes `a`, volume of 24 hours `v`, largest move of a sibling contract in the last hour `sm` and their number `ns`, best prices `yb`, `ya`; **queue:** contracts bid better than us `qb`, at our price `qe`. Header: known to, written at, bids, cash needed, contracts that could not be priced in time.
- **Fills** (`*.score`): only buyers who paid *through* our price. Then everything at our price is gone too, so the queue is already behind us. `vs`, `v5`, `v1`, `vh`: contracts through us in the first second, 5 seconds, minute, hour. Partial fills: `fill` = half of `vh`, at most 100 (verdict); `fill1` first minute; `full` all of it. `at` and `touch`: trades exactly at our price before that, less the queue seen, reported only.
- **Adverse selection:** last price before `pre`, the print `px`, price after 1, 5 and 60 minutes, result.
- **Missed fills:** lines `J`: jumps of 40 cents in contracts of the sample where no bid of ours stood; plus unpriced contracts and missed hours.
- **Cancellations:** lines `C`: trade numbers gone or changed in price or size after 1 and 7 days. The public interface shows no list of cancelled trades and no notices (`/exchange/announcements` answers 404), so a trade repriced by a cash adjustment without touching the tape would not be seen. State this with every result.
- **Costs:** the series' fee type and multiple at settlement. Charge .0175 x p x (1-p) on every maker fill as the main case, and 1 cent worse as the stress.

## Verdict, once
After eight full weeks (1,344 hours), or later when rule N has 250 fills, at the latest after 16 weeks.
**Pass (N):** after the fee, by count above zero with one-sided p < .01 (errors by day or event, the larger); by size (`fill`) above zero; above zero with one cent worse; fewer than 20% of snap-back prints gone or changed after 7 days; at least 80% of hours written in time. **Fail:** by size below zero with 250 fills or more, or half of the snap-backs gone. Else: not settled.
**Registered beside it, own verdict at p < .025:** *cancel after the first order:* the same bids with 1,000 contracts, filled with half of `vs`, by size above zero.
**R3:** the same pass marks with p < .01 by count and above zero by size; pre-stated planning value +1.3 cents.
**Stop early** only for these: loss over $2,000 at 100 a fill; the exchange changes its interface or forbids such reading; more than half of 200 re-read snap-back prints gone. No stopping for a good result, no looking at the profit before the end except by a monitor that prints only hours, files and errors.

## Power
Old tape: error of the mean by count about 61 to 78 cents divided by the root of the fills. To see +15 cents at p < .01 four times in five needs an error of 4.7, that is **170 to 280 fills**. The first test runs set about 740 bids an hour in an eighth of events, so about 1,500 in the quarter now used; at the 2025 rate of 1.9 fills per 1,000 bid-hours eight weeks would give some 3,800 fills. **Do not count on it:** the books seen in the test runs hold a median of 16,000 contracts between the price and our bid, far more than a 2025 runaway of 100 to 1,500, so the rate may be a tenth or less. A tenth still gives 380 fills and a fair test. If fewer than 100 fills come in 16 weeks, that is the answer: the income is gone, whatever each fill earns.
By size, +5 cents against an error of about 3 at the old rate: only a sign, not proof.

## Tests done before handing over
Full runs on 25 December 2026: with an eighth of events 180 s from cold and 38 s warm; with the quarter now used 331 s from cold, when 978 contracts were left for the next run and counted; 40 to 60 KB of records and 70 KB of cache a run, about 3 MB a day in git; a full circle with the clock moved forward (an hour written before, scored from the tape, 246 s); scoring of finished hours on a past window (668 bids; 1,815 R3 contracts); trade numbers read again; results found; bars agree with the tape (6,146.9 contracts both ways). The public limit is shared with other users of this address: the program waits when told to and marks what it could not price.

## To start it
`python3 research/grand3/bids/live/record.py` from any folder; records go to `live/`. First run at minute 35 or earlier (cold start). Then commit `live/log`, `live/chain.jsonl` and `live/state.json.gz` **at once, before the hour starts**; a commit that comes later weakens the proof. With `--poll 50` the run lasts most of an hour, so the bids must be committed by a second process or the option left off. A file named `STOP` in `live/` ends it; it also ends by itself on 1 March 2027. Not tested: a full Sunday of sport, and a week of unattended runs.
