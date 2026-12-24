# Runaway orders in bigger venues: coin options and thin coin pairs
**Answer: no, both registered tests failed.** The cause exists in both places, but in options almost nobody sells that badly, and in thin coins the deep fills are mixed with bad news that costs as much as the mistakes pay. Neither rule should be added to MINT. Paper only, nothing after 30 June 2025, HOLDOUT file not opened. Brackets hold the standard error.

**Order of work.** Plan committed first (32cf1c413). Both rules as planned lost money in the design months. Each got one aimed remedy there, was frozen (3ac619f11), then looked at once.

| Single look | A: bids in BTC and ETH options, March to June 2025 | B: orders under thin coin pairs, January 2024 to June 2025 |
|---|---|---|
| Rule | 50% under the fair price of a minute ago; fair price .005 coin or more; sold at the next mark after 5 minutes less the spread; hedged with the coin | 8% under the price of a minute ago, ranks 101 to 300, no market-wide fall, pair quiet (3% or less) in the hour before; out at half the rebound or 60 minutes |
| Fills | 97 on 39 days | 341 |
| Result | **$12,800 a year (7,600)**, at most $2,500 a fill | **.02 points a year (.18)**, .08% a fill |
| One-sided p (needs < .025) | .052: **fail** | .46: **fail** |
| Double cost | $5,700 (6,800) | -.08 (.18) |
| Without the best 5 days | $465 | -.08 |
| Worst day | -$123 | -.19% |
| Link with MINT, daily | -.02 | .04 |
| In design | $50,900 (21,400), 100 days | .26 (.03) on a third of the pairs, t 9 |

## A. Options: the mistakes are real but tiny
- **Rare.** In four months takers paid or received $4.1 billion of premium in ordinary trades. Those who sold over 50% under the exchange's mark, in contracts of .005 coin or more, got $15,000 in total. Over 20% under: $228,000. The median fill held $27.
- **They do come back.** Before costs the 97 fills made 52% ($19,900 a year (9,000), p .018). The spread, one price step at least, and fees take a third of that. One day (28 May 2025) gave over half of the net profit.
- **Closer bids lose:** 20% under: -$121,600 a year (24,700); 30%: -$25,100 (10,100). In design the mark moved about a third of the way to such a print, or more: the seller often knew something. Under .005 coin a price step is 10% or more of the option, so apparent bargains are only rounding.
- **Selling offers (unlimited loss, not registered) is worse:** 30, 50 and 100% above fair and closed after 5 minutes lost 16 to 21% of premium. Held to expiry, -8 to +3%, no clear result.
- **Capacity:** about $13,000 a year, whatever the account; half that is the prudent figure. A $10,000 or $50,000 limit shows $33,000 to $38,000, but the extra comes from one day.

## B. Thin coins: one order against bad news
- **First cause, found in design:** 5 and 8% falls lose when the pair had risen over 3% in the hour before (the end of a pump). Quiet pairs earned 4.2% a fill in 2021 to 2023, in every year. The remedy followed from that. It did not hold: .1% a fill or less at every depth to 8% since 2024, and .8% (not clear of zero) at 12%.
- **Second cause, found in the look (a finding, not a rule):** the middle fill still earned 4.1%, but 40 of 341 lost over 10% and together cost 9.3 whole stakes, as much as all the others made. Every trade of the fill minutes was read:

| Selling beyond our order lasted | Fills | Mean a fill, by-day error | Lost over 10% |
|---|---|---|---|
| Up to 1 second (one order) | 117 | +3.8% (.9) | 4% |
| 1 to 20 seconds | 138 | -.5% (.9) | 10% |
| Over 20 seconds | 86 | -4.1% (1.4) | 24% |

- So the runaway order pays as in event contracts, but a waiting order cannot tell it from the first second of a flight. Fills in the first four minutes of an hour lost 4.1% (2.0), others made 1.6% (.6). Several pairs often fell together at 07:00 or 09:00 UTC (12 August and 3 October 2024, 8 and 30 April 2025). That looks like exchange delisting notices; I did not check the notices. The second quarter of 2025 alone had 135 fills and lost 1.9% each.
- **A total loss happened:** UFT, bought minutes before its trading ended. A live system would know that date. Without UFT: .08 points (.14), still a fail.
- **Money was there:** over $1,000 traded beyond the order in 94% of fills, median $23,000. But larger orders catch the bad falls: at a $1 million account and 1% an order it lost .45 points a year.
- Most this could be: .02 + two errors = under .4 points a year at .1% an order.

## Checks
Planted effects were found (options sold 40% low: +49%, t 11; coins 10% low for a minute: +8%). Options bought at mark at random sells lost 6.5%, coins at random times .5 to .7%, about the costs. All 341 coin fills are confirmed by single trades. Orders use prices a full minute old.

## Limits and faults
- B's design was too good: 32 forms tried, and 2021 to 2023 had fewer notices. Its forecast error (.07 to .13) was below the true one (.18). The look would still have shown the expected .6 to .8.
- A was weak from the start: even odds at best. It failed narrowly, so "small and not proven" is the fair reading, not "zero".
- Deribit's fee page is blocked here; fees are as given in the task. Its rules on cancelling wrong trades would remove some of the best fills and were not counted.
- Marks are seen only when a contract trades; the exit can be hours later (median 23 minutes in design).

## Not run, because each test had its one remedy
Leaving a coin within seconds if selling goes on, or staying out at the full hour. Both ideas come from the look, so they need new data and second-by-second prices. Expected gain: well under a point a year.

**Files:** PLAN.md, FROZEN.md, `opt.py`, `opt_why.py`, `thin.py`, `thin_calm.py`, `look.py`, `trades_b.py`, `finish.py`; `out/daily.csv` (B as share of account, A in dollars), `out/a_*.json`, `out/b_*.json`, `out/b_fills.csv`, `out/finish.txt`.
