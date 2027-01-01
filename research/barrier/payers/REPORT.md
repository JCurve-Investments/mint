# Track B: income without predicting direction
1 January 2027. Paper only, nothing after 30 June 2025 read. Errors in brackets. Points = per cent a year above T-bills on the money used, unless stated. Who pays and why: MECHANISMS.md. All tries: LEDGER.csv.

**Result: nothing passes after correction for nine main tests (best .16). One payer is clearly real, the holder of a metal trust who cannot redeem, but it is worth only about .1 to .2 points to MINT. One lead is larger and weaker: switching between fixed and floating borrowing cost on Bitcoin and ether.**

| Test | Who pays | Main result | Double cost | Verdict |
|---|---|---|---|---|
| M1a PHYS instead of GLD when cheap, E1's gold, 2018 on | trust holders | +.30 (.39) | -.10 | not passed |
| M1b hedged, fund sold short | same | +.06 (.65) | -.73 | rejected |
| M1b with the future as hedge (PHYS, CEF) | same | +1.40 (.58) | +.61 | promising |
| M1c silver and platinum trusts, never used for choosing | same | +2.10 (.99) | +.76 | promising |
| M1d coin trusts (GBTC and four more) | same | +4.1 (14.5) | +2.7 | rejected |
| M2a pay fixed, collect floating, always, 2023 on | hurried borrowers | -2.2 (3.2) | -2.7 | rejected for today |
| M2b take the better side when they differ by 8 points, BTC and ETH 2023 on | whoever overpays | +2.0 (1.2) | +1.2 | promising |
| M2b on eight fresh coins, 2020 on | same | +2.9 (1.4) | -.1 | promising |
| M3 own gold, sell the future, 2020 on | futures buyers | +.47 (.40) | | cannot tell |
| M4 same delivery hour, dollar against coin collateral, 2023 on | coin holders | -.28% (.20) a trade | -.38% | rejected |
| M5 fade weekend moves in the price of time, 2023 on | weekend traders | +.04% gross, -.16% net | | rejected |

## M1: the gold trusts
- **The mechanism is real.** In PHYS, CEF, PSLV and SPPP the true dates of the stays beat every one of the time-shifted copies. The rule was positive after costs in all four.
- **The money is small.** Since 2018 PHYS strays about .3%. A switch costs .05%, 13 times a year. By year, PHYS with full holding: -.4, -.2, +2.7, +.4, +.7, +1.1, +.3, +.6.
- **It is fading.** PHYS and CEF with the future as hedge: 2022 +2.8, 2023 +1.6, 2024 +.2, half of 2025 +.4. 2020 carries much of the rest.
- **Speed matters.** Same close +1.2 (.5) on E1, next close +.3. The same-close figure uses one closing print for both signal and trade, so it is flattered. Next morning's opening, full holding: +1.25 (.53), all eight years positive, read afterwards.
- **Repair (stress desk):** only gaps over 1% and two spreads, four trusts, future as hedge: +1.30 (.56), double cost +.98; without 2020 +.8; to 2017 only +.5 (.5). 46 trades in 15 years.
- **For MINT:** M1a adds +.12 (.20) at equal swing. The desk on 10% of the account adds +.11 (.05). Link with MINT 0. On MINT's worst tenth of days it gives nothing.
- **Rare loss.** PHYS lost 1.9% more inside a trade, CEF 9%, PSLV 11%. Without redemption, GBTC fell to about half its value. A further 10% gap on a quarter of the account costs 2.5%.
- **Lesson:** a gap closes only where somebody has the right to close it.

## M2: fixed against floating
- In 2021 the perpetual cost 26% a year and the dated contract 16%. Borrowers overpaid for the freedom to leave. In 2023 it was 8 against 5, in 2024 12 against 11, in 2025 4.5 against 6.
- Always taking one side is a bet on funding booms (error 3 points). Switching removes this: fall 2.3, 7 switches a year.
- M2b in BTC and ETH: 2023 +2.7, 2024 +.9, half of 2025 +1.4. One day late: +1.8 (1.4). The same coins in the coin-margined contracts: +1.5 (1.5), nothing at double cost.
- **The eight coins are not usable at size.** All eight dated contracts trade under $1m a day at the median since 2023, and .05% a side is too kind.
- **Repair, hold to delivery:** -1.7 (2.8) and +1.9 (2.4). Rejected. One entry turns it back into a funding bet.
- **For MINT:** on 20% of the account (10% as margin) +.37 (.21) at equal swing before exchange failure. A failure chance of 2 to 4% a year costs .2 to .4, so **plan zero**.
- **Rare loss.** Exchange fails: all 10%. The exchange closes the winning leg in a crash and we re-enter 5% worse: 1% of the account. Largest daily jump of the gap: 1.8% BTC and ETH, 4.8% others.

## M3: gold's financing
- The implied rate is the three-month bill plus .45 (.23) since 2022. After the fund fee and futures costs .30 (.23) remains, on idle money only.
- December 2025 contract against a Treasury of equal length: +.69, +.64, -.37, -.06, -.02, +.46 from 2020 to 2025. No steady payer.
- A small contract is 10 ounces: too big for small accounts. A rise in gold needs cash for margin.
- **Repair, only in stress:** 14 trades, +.05% in all. Rejected.

## M4 and M5
- **M4** paid +.34% (.11) a trade in 2021-22. Since 2023 only 3 of 20 contracts offered it. The gap is .10 to .15% and the trade costs .13% plus T-bills. No second design: there is nothing left to collect.
- **M5** is real: weekend moves of the price of time come back (.076% (.019) on eight fresh coins; midweek .018% (.020)). Cost is .20%. Repair, only moves over .6%: +.06% (.06) net, and midweek gives .16% gross too, so it is ordinary overshooting. Use: if a dated contract must be traded anyway, do not do it on Sunday evening.

## What this says about the barrier
- The payers exist, but their size follows one rule: **the firmer the right to close a gap, the smaller the pay.** Delivery date: gone. Redemption: .1 to .2 points for MINT. No right: large and unsafe.
- None is a cushion on MINT's bad days.
- No combined book was built, because no part stands alone.

## Faults and limits
- M2a's sign was turned on development data before the exam, as written in PLAN.md.
- M1c's pooling and the opening-price reading were fixed after single results were seen. M1 design two came after the exam.
- M1b with the future assumes that the future repays exactly the T-bill. M3 says that this is about right since 2020.
- M3's plan said 2018 on. Yahoo's front month could not be read before 2020, so it is 2020 on. Its first stress test was void (wrong contract month) and was replaced. Silver financing was not tested: no silver spot minutes.
- CEF's metal content (45.4 ounces of silver to one of gold) is from memory. Spreads are assumed, not quoted.
- Funding before July 2022 on coin contracts is rebuilt. Mark prices and forced closing are not modelled.

- Not yet rebuilt by anyone else.

## Next
1. If MINT's gold is held anyway: record both funds' quotes at 15:55 for a year (no orders). It settles whether the +1.2 is there. Worth at most .3 points.
2. Record M2b on BTC and ETH dollar contracts forward.
3. Stop: collateral gaps, coin trusts, weekend basis, gold cash-and-carry.

Daily returns of the two leads: m1s_daily.csv (M1 stress desk), m2b_daily.csv (M2b). Programs: m1*.py to m5.py, d2.py (its M3 part is void), d3.py, fin.py.
