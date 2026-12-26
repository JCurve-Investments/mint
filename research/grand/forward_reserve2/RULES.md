# FWD-RESERVE2: the crypto reserve with a tighter 10% band
Registered 25 December 2026, before its first day (1 January 2027). Paper only: no account, key or order exists. AP approved this change on 25 December 2026 (decision 17). The original, FWD-RESERVE (../forward_reserve), stays exactly as it is, keeps running, and is the comparison. Best MINT and every other test stay as they are.

**The one change.** A pair is brought back to its size when its size is more than **10% away from its target, measured relative to the target**: with a target of 50% of the reserve, that is below 45% or above 55%. It is not ten points of the whole reserve (that would be 40% or 60%). The original waits for 25% relative (37.5% or 62.5%). Everything else is copied: Bitcoin and Ethereum, half each; open above 10% a year and above T-bills over 7 days, close below T-bills; 75% coin, the same amount sold as contract, 25% margin; .15% on every trade, a second line at .30%; Binance's public archive, T-bills from FRED; `reserve.py` differs in one number (and its first line of text).

**Why.** Found after the original was frozen: a pair that has grown holds less margin for its short side. Run over 1 March 2020 to 30 June 2025, the original program would have used up the margin on nine days (13 March, 27 July, 21 November and 28 December 2020; 2, 3 and 7 January and 3 February 2021; 27 November 2024). Its own rule then calls the test failed, although the reserve itself never lost more than 1.2%. With 10% this happens on two days (13 March 2020, 3 January 2021), none since 2022.
| Extra over T-bills, points a year | Since March 2020 | Since 2022 | Worst fall |
|---|---|---|---|
| Original, 25% | 7.9 | 1.6 | 1.2% |
| This, 10% | 7.4 | 1.4 | 1.2% |
| This, 10%, double cost | 6.6 | .8 | 1.4% |
So the band costs about half a point a year in busy years and a tenth or two since 2022: a price for safety, not a gain. The 10% was proposed for this reason and no other value was tried for the choice.

**Judged as the original.** Extra a year over T-bills after costs, looks after 12, 24 and 36 months only, one-sided p below .0167, monthly results, errors widened 1.5 times. Failed early if the reserve falls 3% from its peak at daily closes or a coin's day high uses up the margin. Both tests can't be counted as two proofs: they hold nearly the same positions. **The verdict on the idea is this test's; the original is reported beside it, whatever it shows.** Also reported at each look, without verdict: this minus the original, and the days either would have hit its margin.

**What it can't show.** An exchange failure: all money held there could be lost. Two days in the past would still have broken it, both in violent rises or falls.

**Record.** As the original: one run a month on the 5th, a log that only grows with a fingerprint chain, rules and program frozen in `log/frozen.json`. Nothing before 1 January 2027 is scored.
