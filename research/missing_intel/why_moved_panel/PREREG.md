# MI-1 Track C2 pre-registration: do forced or thin-volume moves reverse in other coins?
Written 23 Dec 2026, before any post-move return of any altcoin was computed. Universe, labels, counts and power came first (`out/universe.csv`,
`out/power.json`). The outcome code was run on random noise only (`run.py fake`).

**Status.** These two tests were **added after Track C's results were known** (0 of 7 passed; B2 forced -0.05, p 0.37; B3 thin volume -0.33, p 0.021,
unstable). They join the campaign Holm family, **which then has 23 tests**. They are an across-asset replication: Bitcoin is excluded and reported apart.
Closest listed failures: B2, B3. **Named change:** 157 coins instead of one asset, about 10,000-14,000 moves instead of 422.

## Universe (point in time)
All 930 USDT perpetuals ever listed in the Binance Vision bucket, delisted ones included; 511 had daily bars before the cut. At 2020-09-01 and then at each
quarter start: the 40 coins with the highest median daily dollar volume over the previous 60 days, at least 54 of the 60 days present. Bitcoin,
stablecoins, metals and index products are out. Fewer than 40 were eligible in 2020 (30, then 36). 157 coins; 22 stopped trading before July 2025 and stay in until then.
A coin's moves count only in the quarters where it is a member. Hourly bars are built from 5-minute bars. **Open interest exists for altcoins only from
December 2021**, so P1 covers 2021-12 to 2025-06 and P2 covers 2020-09 to 2025-06. Nothing after 2025-06-30 is requested.

## Moves: net of Bitcoin is primary, raw is secondary
- **Primary, net:** hourly coin return minus beta x Bitcoin's hourly return (beta over the previous 720 h, cut to 0-3). |z| >= 3 with sigma = root mean square of the
  previous 720 net returns. **Why:** raw altcoin moves mostly are Bitcoin's moves in the same hours, so a raw test would partly re-count the Bitcoin result already seen. The net move is new evidence.
- **Secondary, raw:** Track C's own definition, unhedged. Reported in full, never a pass.
- Per coin a move is skipped if it starts under 25 h after the last kept window ended.

## Labels: Track C's rules and cut-offs, unchanged
FORCED = hourly open-interest change in the lowest 5% of the coin's last 30 days, and abnormal taker flow in the move's direction. THIN = hour volume under e x (2.7x)
its same-hour 30-day median. INFO (control) = CPI, payrolls or FOMC in the hour, or EUR/USD >= 2 sigma in the matching direction.

| Net moves | n | FORCED | THIN | INFO | with open interest |
|---|---|---|---|---|---|
| 2020-09 to 2025-06 | 13,630 | 1,978 | 3,777 | 1,072 | 9,920 |

## Tests (exactly two)
y = sign(move) x [ln coin return - beta x ln Bitcoin return] / (sigma x sqrt 24), from the open of the 5-minute bar **5 minutes after the hour ends**, held **24 h**.
If a coin stops trading for good inside the window, its last price is used. An archive gap over 1 h makes the outcome missing.
Regression of y on the three flags (coefficient of interest first) plus Track C's controls: log|z|, log sigma, 30-day trend, prior 24 h, funding (all aligned
with the move), direction, 6-hour block. **Changes, needed for a panel:** year dummies replace the half dummy; added log liquidity rank, Bitcoin's own z in the hour (aligned), and a dummy for missing open interest. Every move has equal weight.

| Test | Coefficient | Sample | Predicted |
|---|---|---|---|
| **P1** | FORCED | moves with open interest | negative |
| **P2** | THIN | all moves | negative |

**p-value:** one-sided, bootstrap of whole **calendar weeks** (all coins together, 20,000 draws, regression refitted). The week is the independent unit.
**Placebo:** the label, net of the controls, is rotated in time order by a random offset (5,000). This keeps its clustering and breaks the link to outcomes.
**Tradable rule per test:** fade every FORCED (P1) or THIN (P2) net move, hedged with beta x Bitcoin perpetual, same entry and exit.
**Costs per side:** coin 0.05% taker fee + spread and slippage of 0.03% / 0.05% / 0.08% for liquidity rank 1-10 / 11-25 / 26-40 + 2% of daily volatility; Bitcoin leg 0.05% + 0.03% + 2% of
its daily volatility, times beta; plus the actual funding on both legs. The spread tiers are assumptions, not measured. Reported at x1 and x2 (funding not doubled).

**Pass rule, all required:** campaign Holm p < 0.05 (23 tests); placebo p < 0.05; predicted sign before and after 2023-01-01; rule's mean net value above zero at costs x1.
A coefficient that passes without the money is reported as "mechanism present, not tradable".

## Power, before outcomes
Noise measured on pseudo-outcomes: the 24 h return 7, 14, 21 and 28 days *before* each move. 80% power, one-sided; units are forward standard deviations (net: 1 unit = 4.3%).
| | Moves | Weeks | Effective weeks | Effective days | Standard error | Smallest effect p < 0.05 | At campaign level (first Holm step) |
|---|---|---|---|---|---|---|---|
| P1 net | 9,904 | 185 | 117 | 351 | 0.038 | 0.09 | 0.14 |
| P2 net | 13,614 | 252 | 182 | 784 | 0.027 | 0.07 | 0.10 |
| P1 raw | 10,416 | 185 | 127 | 369 | 0.035 | 0.09 | 0.13 |
| P2 raw | 13,965 | 252 | 163 | 574 | 0.034 | 0.09 | 0.13 |
Effective = Kish count of each cluster's share of the label's information. Returns after large moves are noisier than quiet ones (Track C: SD 1.2-1.5 against 1.0), so expect limits **about 1.4 times
larger: P1 0.13 / 0.19, P2 0.09 / 0.14**. The effect that matters is about 0.15, so the test is adequate, with P1 marginal at campaign level.

## Secondary (reported, never a pass)
Raw moves; Bitcoin alone; years; liquidity tiers; up and down moves; delay 0, 5, 15, 60 min; horizon 1, 4, 24, 72 h; weights 1/sqrt(n) and 1/n per day; class means; unhedged rule.
**Attack on any positive result:** drop the most influential days and coins; entry at the average traded price of the 5-10 minute bar and entry one bar later (bid-ask bounce); drop delisted coins; same-day comparison (day fixed effects);
long side only; cut-offs (volume log ratio 0.7 to 1.5, open interest 2%, 10%, 20%, z 2.5 and 4); volume and open interest as continuous variables; portfolio against the plain Bitcoin trend rule and buy-and-hold if the rule is positive.

Everything is HISTORICAL. An altcoin effect would be evidence about the mechanism, not proof for Bitcoin or gold.
