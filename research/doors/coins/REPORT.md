# COINS: are old Bitcoins that move really sold, and does it matter? (2 January 2027)
Paper only; chain and prices to 30 June 2025. Errors in brackets. Independent review: ../review_coins/REVIEW.md, which overrides this text.
**Answer: we can now tell delivery for sale from a mere move, and it does not help.** No fall follows deliveries, the two kinds do not differ provably, and no form adds to MINT.
- **New data:** the whole public chain read once (8 columns, 227 million coins of 1 BTC or more, 123 million addresses). Totals match Open Bitcoin Metrics (rank link .997 to .999).
- **Sorting, causal, no name lists.** By owner (build2.py): delivered for sale 11% of old value to 2018 and 17% since, mere moves 79% and 73%, back to the same owner 10%. Delivered coins follow exchange inflow (weekly link .46, .48), mere moves less (.24, .22). Coinbase's own move (Dec 2018), the stolen Bitfinex coins (Feb 2022) and Mt. Gox (May 2024) all fall outside "delivered".

| Planned test (next 5 days, a full day late) | 2013-18 | 2019 to June 2025 | Holm over 7 |
|---|---|---|---|
| T5 rebuilt from the raw chain (not a new try) | +.113 (.047) | +.101 (.037) | - |
| C1 delivered, first sorting, others held equal | +.031 (.046) | -.010 (.041) | 1 |
| C2 still asleep after a week | +.057 (.043) | -.001 (.036) | 1 |
| C3 delivered, 3 years or older | +.008 (.060) | +.047 (.042) | 1 |
| C5 delivered, sorted by owner, others held equal | +.067 (.046) | +.056 (.038) | .98 |
| C6 leaving a service | +.022 (.048) | +.010 (.040) | 1 |
| C4, C7 worth beside whole MINT, points a year (book mended) | | -1.12 (1.28), +.19 (1.15) | 1 |

- **Reviewer's own sorting, all years:** delivered +.063 (.033), moved +.087 (.032), difference -.025 (.032).
- **Root:** old coins move mostly in rising markets. The clue seems to mark activity of long holders in a rise, not supply that presses on price. That reading came after the results.
- **Could be missed:** a selling effect under about 1% in five days.
## Faults
- REST in build.py knows up to seven later days. Found by the reviewer. The sentence "the link sits in REST" is withdrawn; dated right it is +.058 (.043).
- The books in worth.py and worth2.py traded one day earlier than planned. The mended figures are the reviewer's. T5's comparison line in these files has the same timing and is not used.
- The first sorting was repaired once, and the second built, before any price was read for it. The second design saw the same late years as the first.
- First build of owners was stopped after 18 minutes (slow routine) and rewritten; no result existed.
