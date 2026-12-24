# FUNDAMENTAL-1 taxcost: plan (24 Dec 2026, written before any new outcome)
Seen before writing: the audit, RESTING-1, the tax and cost notes, web search extracts on tax rules, and my own rerun of the audit ledger (all headline numbers match, `base/headline.py`). No structure or slower rule has been run after tax by me.
Not advice. The user's residency, status and accounts are unknown; every tax case is hypothetical.

## Ledger
`led.py`: one dollar ledger, 6-hour steps, 2020-01-01 to 2025-06-26 and 2016-01-01 to 2025-06-30. The four Bitcoin books share one real position (their orders net). Real lots, first in first out. Checked for conservation of money and against hand-worked trades. All positions are taxed as if sold at the end.
**Base case (entry-level account):** trend by perpetual, .05% fee + .04% slippage a side; funding = Binance dated rate x .354 (MINT's Kraken-like level; 8% x .354 before 2020); pair coins .80% + .05% a side, perpetual leg .09%, resized when 10% off; gold fund .05% a side, .40% a year; halves reset monthly; T-bill less .25% on idle gold-half cash, nothing on the Bitcoin half.
**Equal risk:** all trend holdings multiplied by one number so that daily volatility (tax payments excluded) equals the base case's. The number and the largest exposure are shown.
**Error:** 91-day blocks of the daily difference to base, 90% range. For after-tax figures each year's tax is spread evenly over that year's days.

## Part 1, waterfall (descriptive)
One layer at a time in this fixed order: no costs at all with idle cash at T-bill; idle cash drag; exchange fees; spread and slippage; trend funding; pair funding income; pair upkeep (coin and perpetual fees); fund fee; one hour late; monthly instead of free daily resets; minimum order sizes and the $.35 minimum broker fee; then taxes. Accounts of $1,000, $10,000, $100,000. Smallest perpetual order $107 (.001 BTC) and $11 (.0001 BTC), coin $11, gold fund share $65.

## Part 2, structures (exploratory; each at equal risk, normal and doubled trading costs)
Venue: Binance-type, Deribit-type, Coinbase-type, India with GST. Pair: dropped; dropped with idle Bitcoin cash in T-bills; coins resting (measured .109% bad fill). Resets: none, quarterly, daily, 5-point band. Trend band .3 and .4 instead of .2. Gold: fund at .10% a year; futures (no fee a year, .03% a side, full T-bill on cash, financing at T-bill); token (.40% + .05% a side at an entry venue, no yearly fee). Bitcoin trend by coin at .80% and at .10%; by spot fund (.05% a side, .25% a year, only at 18:00 UTC on US trading days; not on sale before Jan 2024, so "as if"); by dated futures (measured Binance quarterly price gap, rolled 7 days before expiry, 2020-08 on). Full Binance funding. Best combination of those with a positive before-tax effect, labelled as chosen after looking.

## Part 3, tax cases
ZERO; IN-VDA (31.2% on every winning coin and perpetual disposal, no loss relief, costs not deductible; fund gains short-term 31.2%, long-term 13% with loss relief); IN-SPEC (perpetuals net as speculative business, 4-year carry; coins as before); IN-BUS (perpetuals as other business, losses usable against other income of the account, 8 years); IN-CO (Indian company, 25.168%, coins 34.32%, retained; and paid out); NET15, NET20, NET30 (all gains, losses, costs and interest net each year, losses carried forward); DEFER13, DEFER30 (nothing until the end, then 13% / 30% of the total gain).

## Part 4, slower rules
Family fixed now, 15 rules: look-back 30, 60, 90, 150 days or the mean of the four, each with (a) band .2, (b) band .4, (c) size fixed at entry until exit. Structure: perpetual, no pair, idle cash in T-bills. For ZERO, IN-VDA, NET30 separately: pick the rule with the best after-tax growth at equal risk on 2016-2019 and score on 2020 to June 2025 against the present rule; again choosing on 2016-2021, scoring on 2022 to June 2025. Exploratory (used history).

## Confirmatory (new evidence: this question was never asked on other coins; their prices were used for other questions)
Coins: every Binance USDT coin except Bitcoin and stablecoins, dead ones included, with 730+ days of data and median turnover above $2 million a day in its first 365 days; scored after day 365. Account per coin: 30-day against 90-day trend, volatility target 40%, cap .85, band .2, daily close, .15% a side, pooled average cost. Slow scaled to fast's before-tax risk. Equal-weight mean across coins each day, 91-day blocks.
- **C1**: at 31.2% on each winning disposal with no loss relief, 90-day minus 30-day after-tax return, points a year. Sign: positive.
- **C2**: how much that tax moves the comparison: (90 minus 30 after tax) minus (90 minus 30 before tax). Sign: positive.
Shown beside them: 60, 120, 150 days; doubled costs; the same tax with yearly netting.
Controls: 200 worlds of these coins with days shuffled (no trend); how often the test rejects when the true difference is set to 0, and when 2, 5 and 10 points are planted.

## Amendments (after results were seen)
- Added after looking: a lowest-cost combination; bands .25 and .35; the legal form tested on identical trades; the spot fund taxed as if it were a coin; the split of C2 into "refusing loss relief" and "a tax takes a share of any difference"; doubled costs after tax.
- The no-trend control showed the 91-day block error to be too small on the coin panel (13.5% false finds at a 5% line in 200 worlds). C2's p is therefore given with the error widened by the measured factor (about 1.2). C1 and C2 themselves were not changed.
- The "shuffled days" control keeps each coin's own dates, so part of the link between coins is lost in it.
