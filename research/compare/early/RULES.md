# FWD-EARLY and the one-market accounts: two additions beside the frozen paper tests

Asked for by AP on 26 December 2026, 10:55 UTC: start all five paper portfolios at once with the same money and one common time, keep the official start of 1 January, and show how each strategy does on Bitcoin alone and on gold alone. Paper only. No real money, no exchange account, no key, no order.
No frozen test is changed: FWD-V1, FWD-LONG200, FWD-REFINED, FWD-MIX and FWD-COMPARE go on as they are. The programs of FWD-COMPARE (`../forward`) are used unchanged; `early.py` only gives them another start, another end and another share of the money.

## 1. Two periods
| Period | From | To | Accounts |
|---|---|---|---|
| **early** | 26 December 2026, 18:00 UTC | 1 January 2027, 00:00 UTC | the five combined accounts, and each on Bitcoin alone and on gold alone: 15 in all |
| **official** | 1 January 2027, 00:00 UTC | as long as FWD-COMPARE | Bitcoin alone and gold alone: 10. The combined accounts are the official tests themselves |

Every account starts with its own $10,000. The official ones start again at $10,000; early results are never carried over, joined to them or used in a verdict.

## 2. The combined accounts of the early period
Same rules, shares, reserves, costs and crash orders as in FWD-V1, FWD-REFINED and FWD-COMPARE. Nothing is held on 26 December, as neither market is in an uptrend, so nothing has to be taken over. The refined accounts still buy their coins with an equal contract against them, and pay for that.
**The first, shorter day:** only the hours from 18:00 count for prices, funding, interest and fees. Funding is charged for these hours at the day's average rate, as the tests do on every day. The decisions of 18:00 UTC are the first that count.
**CORE** starts in cash and trades at New York closes. Its first session is Monday, 28 December. Its pools are bought then and set back again at the first session of a month.

## 3. The one-market accounts
All $10,000 follow one half of a strategy.
- **Best MINT:** its own logged day, split into the Bitcoin half (price, costs, funding on waiting money) and the gold half (price, costs, T-bill interest). On every full day, half of the two together must give the logged day, or its figures are not renewed. Its three accounts are not saved as rows of their own: they are worked out from FWD-V1's log, which can't change unnoticed.
- **Refined MINT, GROWTH, full trend:** their ledger at twice the share of one half, the other half empty. For Bitcoin that is 75% coins with a contract against the part the rules don't want, and 25% T-bills. For gold it is the cheap gold fund and T-bills. Refill limits and rest zones grow in the same proportion.
- **CORE:** its trend pool with all money in IBIT or in GLDM, whole shares, T-bills for the rest, a rest zone of 4 points.
- **Decisions, sizes, brakes and the 200-day rule are the strategy's own.** Nothing is chosen for one market.
- **Left out:** crash orders, CORE's reserve and its extra T-bills, and GROWTH's size of 90%, because they belong to the whole portfolio, not to one market.
- **Alike on purpose:** refined MINT, GROWTH and full trend share one gold rule, so their gold accounts are the same until the corrected brake acts. Best MINT differs from refined MINT only by how it is held. In Bitcoin, GROWTH and full trend differ only when the brake acts.
- One market alone swings about twice as much as the two together. These accounts show where the profit comes from. They are not a proposal to hold one market alone.

## 4. Prices, sources, records
- Early: collected by the programs of FWD-REFINED and FWD-MIX from the same public sources, saved in `log/early` with a fingerprint chain. Official: the inputs FWD-REFINED and FWD-COMPARE saved; nothing is read twice.
- A price that is missing makes the day wait. A decision written down late is marked. On a New York holiday, which has no T-bill rate, the rate of the working day before counts. That rate is published one or more days late, so CORE's rows arrive later than the others'.
- Every run works out every row of the twelve other accounts again from the saved inputs and stops if one differs.
- The "newest estimate" on the pages values an account at the last full hour or the newest price. It is never saved as a row and never part of a result. Gold stays at its last close in it. For Best MINT and CORE it uses what they held at their last finished day.

## 5. What it can show
The early period has five and a quarter days. It shows that the accounts, records and pages work. It says nothing about profit. The one-market accounts have no verdict of their own: the looks of FWD-COMPARE stay the only registered comparison. No yearly figure is worked out from days.

## 6. The program on past days (January 2020 to June 2025, simulated, 3% yearly funding)
Return a year / worst fall. The combined accounts repeat the published figures (refined MINT 26.6 / 11.9, GROWTH 24.3 / 8.5, full trend 27.4 / 9.6).
| | Bitcoin alone | Gold alone |
|---|---|---|
| Best MINT | 39.1 / 25.8 | 11.0 / 15.7 |
| Refined MINT | 41.5 / 25.2 | 11.6 / 14.7 |
| Refined GROWTH | 40.5 / 19.3 | 11.6 / 14.7 |
| Refined CORE | 37.9 / 23.1 | 11.6 / 14.6 |
| Full trend | 42.1 / 19.3 | 11.6 / 14.7 |
| Simply holding | 63.5 / 76.6 | 15.4 / 21.3 |

The rules were designed on much of this history, so new days should be expected to give less.
