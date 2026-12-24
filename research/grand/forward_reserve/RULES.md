# FWD-RESERVE: does a hedged funding reserve beat T-bills on new days?
Registered 24 December 2026, before its first day (1 January 2027). Paper only: no account, key or order exists. Best MINT, FWD-V1, FWD-LONG200, FWD-CARRY and every other test stay as they are.

**Idea.** Traders who borrow to buy Bitcoin and Ethereum often pay a fee (funding) to those on the other side. Holding the coin and selling the same amount of its contract earns the fee without a view on price. MINT would use this only for the 40% of the account it keeps in reserve.

**Rule, never changed.** Bitcoin and Ethereum, half the reserve each. At 00:00 UTC, from data of complete days:
- open a pair when its funding over the last 7 days is above 10% a year and above T-bills; close it when that rate is below T-bills;
- 75% of the pair's money in the coin, the same amount sold as contract, 25% kept as margin; money not in a pair earns 3-month T-bills;
- bring a pair back to its size only when it has drifted by more than a quarter; every trade costs .15% of its amount, both legs together. A second line charges .30%.
- Data: Binance's public archive (daily closes of coin and contract, funding), T-bills from FRED.

**How it is recorded.** The archive publishes funding once a month, so the run on the 4th works out the whole past month at once. That is honest because `reserve.py` is frozen by its fingerprint (`log/frozen.json`) before the first day and the prices are public and can be checked by anyone. The log only grows and each row carries the fingerprint of the row before it. This differs from FWD-CARRY, which logs Bitcoin alone on Kraken prices and another entry rule.

**What is judged.** Extra a year over T-bills, after costs. Looks after 12, 24 and 36 months only, one-sided p below .0167 at each, monthly results, errors widened 1.5 times because months resemble each other. Stop early and call it failed if the reserve falls 3% from its peak at daily closes, or a coin's day high uses up the margin (reported as `margin_hit`). Beside it, no verdict: 60% of the 200-day account of FWD-LONG200 plus 40% of this reserve, against 60% Best MINT plus 40% T-bills.

**What to expect.** Past extra: +7.8 points a year since 2020, +1.4 (error .9) since 2022, nearly all of the gain from 2020 and 2021. After three years a true extra of about 2.5 points would be found 8 times in 10; 1.4 points usually not. Two coins were chosen over 30 after seeing results, because they need far less trading and margin care.

**What it can't show.** An exchange failure. Everything held there would be lost, up to 40% of the account. If nothing is recovered, a yearly chance of about one in 70 cancels an extra of 1.4 points.

**Checked before the start.** On September 2024 to June 2025 the program gives the research series back to within .3 points in all (5.0% against 4.8% over ten months). The differences: fees are booked the day after the trade instead of the same day, and a pair that has grown is trimmed only after a quarter's drift, never daily. Prices from July 2025 on are read only from December 2026, to warm up the 7-day funding average; nothing before 1 January 2027 is scored.
