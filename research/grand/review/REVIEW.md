# Independent review of GRAND-1
My own code, written from PREREG.md before I read frontier/income.py. MINT itself was not rebuilt: its daily record comes from dd.py. No data from 1 July 2025 or later was used. All numbers are in results.json. "(x)" is one standard error.

## Corrections first
1. **The income book books a false profit of 1.65% on 1 April 2022.** The contract file has no prices for 49 coins that day. The code then counts the coins' rise and no loss on the short contracts. (My first version had the same fault.) Repaired, 2022 is 1.7%, not 3.1%.
2. **"+1.2 points a year over T-bills since 2022" becomes about +0.5.** The false day is worth 0.4. The other 0.25 comes from measuring against a T-bill series that pays less than the one the book itself earns (3.87% against 4.13%). With 0.15% also charged for keeping the coins at equal amounts every day, it is **-0.6**; with doubled fees and no levelling charge, -2.3.
3. **The 0.87% worst fall assumes margin is topped up perfectly, at no cost, on one exchange that never fails.** It should not be quoted as the risk of this book.
4. **F1 borrows.** Its mix uses 2.0 times the account's money on average, 3.1 at most, and more than the account on 91% of days, with no interest charged. At 1.5% interest F1 is -3.5 (4.1), not -2.1. The verdict does not change.

## Claims
| Claim | Theirs | Mine | Verdict |
|---|---|---|---|
| Income book, 2020 to June 2025 | 12.3% a year, fall 0.87% | First rebuild 11.9%, 0.93%. Repaired: 12.0%, 0.90%. With levelling cost: 10.4%, 1.0% | With correction |
| By year | 17.8, 35.4, 3.1, 4.3, 9.8, 0.7 | 17.4, 35.2, **1.7**, 4.3, 9.7, 0.7 | With correction (2022) |
| (a) 60% MINT + 40% income, since 2020 | 20.1%, fall 7.0% | 19.9%, 7.0%; with levelling cost 19.2%, 7.1%; without margin top-ups 16.8%, 7.7%. T-bills instead: 15.7%, 6.9% | Reproduced, but the gain is from 2020 and 2021 |
| Same, since 2022 | nearly nothing gained | +0.3 (0.5) points a year; -0.2 (0.5) with levelling cost | Reproduced |
| (b) Sharpe needed for 30% a year | about 8, 3.3, 2.2 for falls below 1, 5, 10% | 7.9 to 8.3, 3.2 to 3.4, 2.1 to 2.3 | Reproduced (normal days; real markets need more) |
| (c) Skipping every loser | 37% a year, fall 7.7% | 37.1%, 7.7% | Reproduced |
| (c) Reader accuracy to beat MINT | 73% raw, 60% at equal risk | Since 2020: about 72% and 62%. **Since 2015: about 78% and 66%** | With correction |
| (d) F1 | -2.1 (4.2) | -2.1 (4.1), before interest | Reproduced; hidden borrowing |

**On (c).** These are coin-flip points: half of such readers still lose to MINT. To win in about 80% of histories since 2020 a reader needs over 80% raw, or about 75% at equal risk. Their table used 25 draws per level, which is noisy; I used 400.

**On (d).** Each part is measured above T-bills once, and only once. Two small costs are missing from the parts (the gold fund's 0.4% fee and daily resets). Both flatter F1, which still missed.

## Income book: what I looked for
- **Dropped losses:** the "ignore moves above 30%" filter hides no loss on a held coin. The 5% gap filter hides none either: the loss is booked before the exit, and a 2% or 50% limit gives 11.9% and 12.0%. The worst day (-0.8%, 18 March 2025) is a real one: BNX's contract stopped for a relaunch while the coin fell 11%.
- **Funding timing:** midnight funding is credited to pairs opened at that same midnight. Fixing it costs 0.1 points a year. Deciding a day later costs 0.2.
- **Dead coins:** they are in the list. LUNA was last held in December 2021 and FTT never, so no collapse was hidden, but the rule did not foresee them either. About 5% of top-30 places have no matching coin name and are left out.
- **Fees:** 0.15% covers exchange fees only, with nothing for the spread. Doubled, the repaired book makes 9.1% with a 2.6% fall.
- **Margin:** 25% against a 75% short is used up when a coin rises about 30%. That happened within a day on 246 of 37,364 coin-days, on 180 dates; three coins more than doubled. If each coin's margin stands alone and is refilled only at the daily close, the book makes **6.4% a year with a 5.7% fall** (4.9% and 6.8% with levelling cost), and earns 4 points a year **less** than T-bills since 2022. One shared margin pot mostly avoids this, but would have run short on up to two days in March 2025 unless idle cash was added.

**Honest worst fall.** About 1% at daily closes if margin is shared and watched all day; 6 to 7% if it is not. Neither includes an exchange failure.

**Exchange failure.** Coins and contracts sit on the exchange, so a total failure loses the whole amount held there: up to 40% of the account in the 60/40 mix. Losing 20% of the book would cost about 40 years of the extra earned since 2022. A yearly chance of total loss of only 0.5% cancels that extra.

## News and learning (one number each)
- **News, share of the move done at the stamp:** theirs 7.6% for big stories, 8.8% at random times. Mine 8.8% (0.7) against 7.6% (range 6.9 to 8.3). The order flips with the method, so there is no clear difference either way. "Little information in an ordinary headline" follows. "No more than a random moment" is slightly too strong: I find somewhat more movement in the two hours after a story (1.56 against 1.37 times normal; not tested for chance). I used their list of stories and corrected clock.
- **Learning, do books from different targets move together:** theirs 0.77 to 0.88. Mine, for three of the six targets, 0.87 to 0.96, and 0.91 to 0.98 with the halves swapped. Reproduced, on their stored panel. "The target is probably not the main problem" follows for these eight price inputs only. "Weak information" is the best supported cause, not a proven one.

## Not checked
MINT's engine, the T-bill part of MINT, the yearly-choice frontier (F2), the chances table (F3), 6-hour or finer prices for the income book, and the learning team's L3 gap.
