# STRENGTH-1: does the share-strength strategy (FUND-MOMENTUM) survive? Rules written 24 Dec 2026, before any outcome
AP's request of 24 Dec 2026, 09:18 UTC, Track 2. Paper research. MINT, paper portfolios, frozen tests and earlier verdict files are not changed.
## Seen before writing
RESOLVE-153's results for FUND-MOMENTUM and both audits. From the new data only: which countries exist, first and last dates, numbers of shares. No return was looked at.
## The rule under test (unchanged)
Inside each country buy the third of shares that rose most from 12 months ago to 1 month ago, sell the third that rose least, renew monthly.
## Why a new dataset
Every earlier test used shares that still trade today, 7 to 24 a country. New: Global Factor Data (Jensen, Kelly, Pedersen; free for non-commercial research, public Amazon storage), monthly and daily winner-minus-loser returns for about 70 countries, thousands of shares, **dead shares and their final losses included**, capped size weights, in US dollars. Code `ret_12_1`. Everything from 1 July 2025 on is thrown away while the file is read, before anything is computed.
## Sets of countries
- SAME: the 17 groups of the old test (us gb de fr jp hk in br au ca kr tw ch za mx, Nordics = se dk no fi, South = es it nl).
- NEW: every other country, months with at least 20 shares in the smaller side (`n_stocks_min`), at least 120 such months. Never used in any MINT study.
- SHORTABLE: rich markets where outsiders can borrow shares widely: us gb de fr jp au ca ch se dk no fi es it nl be hk sg. The money result uses this set.
## Book
Each group: return divided by its own spread over the previous 36 months (at least 24), equal weights over groups, months with fewer than 20 shares a side left out. Whole book scaled by its own past spread.
## Costs (a side of trade; a year for lending), charged on trading measured in our own share panel for the same rule
| | trading, rich | trading, poorer | lending fee, rich | poorer | dividend tax |
|---|---|---|---|---|---|
| Light (old test) | .05% | .05% | .5% | .5% | none |
| Base | .10% + purchase tax | .25% + purchase tax | 1.0% | 3.0% | 15% of a 2.5% yield on the bought side |
| Heavy | .20% + tax | .50% + tax | 2.5% | 6.0% | 25% |
Purchase taxes, average of both directions (general knowledge, checked where the web allows): UK .25, France .15, Italy .05, Spain .10, Hong Kong .10, Switzerland .075, Korea .10, Taiwan .15, India .10, South Africa .125, others 0.
## Confirmatory tests (Holm over four, one-sided)
1. SAME, base costs, all years: reward for risk above zero.
2. NEW, base costs, all years: above zero.
3. SAME, base costs, January 2015 on: above zero.
4. SHORTABLE, base costs, daily, as a book of 20% of MINT's risk beside MINT: gain at equal risk above zero (`res.judge`, unchanged).
## Why it weakened (descriptive)
Difference before and after 2015 and July 2020 with error; best and worst months; every possible start year; bought side against sold side, each less the market; rebounds after market falls; how far shares differ from each other; how alike the countries are, and how surprising 17 of 17 is when they move together.
## Alternatives (SHORTABLE, same costs)
6-1 months; 12-7 months; strength after removing market, size and value effects; average of 3, 6, 9, 12 months; size cut when its own last 126 days were wild (cap 2); half size after a two-year market fall; nearness to the 52-week high; half strength, half cheapness; bought side only, hedged with the whole market (no single-share shorts). **Choice is made on data to December 2014 only and judged once on January 2015 to June 2025.** Each is also compared with the plain rule, Holm over nine.
## Real money check
Funds that follow the rule, against the plain fund of the same market, dividends included, fees paid: MTUM-SPY, IMTM-EFA, EEMO-EEM, XMMO-MDY, IEFM.L-IMEU.L (or nearest), IWMO.L-IWDA.L. Smallest account for which the many small orders make sense.
## Final status
- **Supported**: tests 1 and 2 pass after Holm, and test 4's gain is above zero at base and heavy costs with at least 95% chance.
- **Rejected**: upper end of the 90% range of the gain beside MINT at base costs is at or below zero, or net reward for risk in SHORTABLE since 2015 has its upper end below .10.
- **Awaiting specific evidence**: anything else where a named, obtainable observation could settle it (state how long).
- **Research exhausted**: anything else.
A Devil's Advocate who built none of it checks the strongest findings before the report.
## Amendments
1. (After the first run of test 4.) A fault of ours: the daily book moved money from a country closed for a holiday into the open ones, which nobody can do. Sizes are now set once a month and a closed market earns nothing. First, faulty result: +0.98 (0.75), p .096 at base costs.
2. (After looking.) In the alternatives, all versions are now compared on the same months; before, the choice to 2014 mixed different first dates. Before the repair the script chose "size cut when wild", after it "own strength"; neither beat the plain rule after 2014.
3. (After the Devil's review.) All identifiable costs now also include resizing (3.4 units a year) and .5% a year for financing (assumption). Main money figure: +0.57 (0.74). The trading of "own strength" was measured (13.6 units) instead of assumed. A false price in IMTM (12 February 2015) is repaired.
4. (After the Devil's review.) Status changed from the author's draft "awaiting specific evidence" to "research exhausted": no cost figure could make the plain rule pass or fail these rules, and forward profit alone would need more than 45 years.
