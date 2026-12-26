# Second independent review: MINT, the 200-day rule and the 60/40 candidate
Own engine (`engine.py`), nothing from 1 July 2025 or later, all numbers in `results.json`. "(x)" is one standard error.

**Limit on independence.** While looking for the data loaders I printed the first 80 lines of `dd.py`, which include the size functions and part of the cost lines. So my MINT part is not blind. The 200-day part, income book and mixes are.

**First numbers, before any comparison (return, worst fall):** MINT 24.8%, 12.6%. MINT + 200-day 24.3%, 9.7%. 60% MINT + T-bills 15.7%, 7.0%. Income book 12.0%, 1.1%. Candidate 19.5%, 5.5%; since 2022 14.4%, 5.5%. Gain +3.9 (1.6), since 2022 +1.6 (1.0).

**My own fault, corrected:** my income book held up to 115% of its money. Capped at 100%, as theirs is, it makes 11.3%.

| | Theirs | Mine, final | Since 2022, theirs / mine |
|---|---|---|---|
| MINT | 25.0%, 12.0% | 24.8%, 12.6% | 18.5 / 18.4 |
| MINT + 200-day | 24.6%, 9.7% | 24.3%, 9.7% | 21.7 / 21.2 |
| 60% MINT + T-bills | 15.7%, 6.9% | 15.7%, 7.0% | 12.6 / 12.7 |
| Candidate | 19.6%, 5.6% | 19.2%, 5.5% | 14.8 / 14.3 |
| Gain at equal risk | +4.1 (1.5) | +3.7 (1.5) | +2.0 (1.0) / +1.5 (1.0) |

## Where we differ
- **Bitcoin sizes are identical** at every 6-hour mark. Gold differs on 24 days: they add the fund's fee back before taking the 50- and 200-day averages, I used the fund's own price. With theirs I get 25.0% and 11.9%.
- **"A change of state trades at once" is not in their code.** It waits for the 0.2 band. As written, the rule costs MINT + 200-day 0.2 points (0.5 since 2022) and the candidate 0.1 (0.3).
- **The gain formula scales T-bill income along with the risk**, and their T-bill line pays 0.25% a year too little. Together this flatters the gain by 0.2 (3.9, not 4.1; since 2022 1.85, not 1.99).
- **The written pair rule is not what the code does.** The code always holds .75 in coins and nets the futures. Resizing the pair, as the words say, would cost MINT about 1 point a year.

## Attacks on the candidate
- **Since 2022 the income book adds almost nothing.** 60% (MINT + 200-day) + T-bills alone gains +1.4 (0.9); with the income book +1.5 (1.0). Since 2020 it is the reverse: 200-day rule +0.3 (0.9), income book the rest.
- **Years left out, gain:** 2020 3.3, 2021 2.3, 2022 3.7, 2023 4.5, 2024 3.7, 2025 4.4.
- **Without the best five of 70 Bitcoin trades:** candidate 7.5% a year, fall 5.5% (since 2022 4.7%). MINT 4.9%, 13.8%. 60% MINT + T-bills 4.1%, 7.4%. T-bills paid 2.7%.
- **Average month** (Bitcoin up over 5%, 32 months / down over 5%, 20 / between, 14): MINT +5.4, -1.8, -0.3. 60% MINT + T-bills +3.3, -1.0, -0.1. Candidate +3.5, -0.7, +0.2.
- **Resets charged .10%:** daily 19.1%, 5.5%; monthly 19.3%, 5.5%. Daily resets do not flatter it.
- **Harsher settings, return and gain:** income fees doubled 17.9%, +2.5 (since 2022 +0.3); each coin's margin alone 18.3%, +2.7 (+0.8); half the funding 16.2%, +1.0 (+0.2); trading costs doubled 18.1%, +3.8; Bitcoin 6 hours late 19.1%, +3.5; income a day late with midnight funding moved 19.1%, +3.6.
- **Lookahead, borrowing, double counting:** none found. My holdings rebuilt with data ending June 2023 do not change (I did not run that test on their code). Bitcoin's real funding instead of the flat 3% gives the candidate 20.7%, so 3% is not flattering.
- **Start date matters.** The brake was still on in January 2020 because of 2018 and 2019. Starting its index in 2020 gives MINT 27.1%.
- **Exchange risk is not in the 5.6% fall.** On average 60% of the account, at most 70%, sits in coins and contracts.

## Numbers the rules left silent (taken from dd.py)
20-day volatility is a fading average with a 20-day half-life, on 24-hour moves for each hour and on sessions for gold (252 days); a plain window gives MINT 24.5%, 15.6%. Bitcoin cost .08% + .02 x daily volatility. Gold cost .32% + .02 x daily volatility. Upkeep of the pair 1% a year. T-bills less .25% on idle gold money. Books start 21 July 2015. My own choice: the 10% limit is on the coin side; on coin plus margin the income book makes 11.5%.

## Not checked
Falls inside the day, the raw Bitcoin file before 2017, coin names that do not match, live fills, tax, and the forward test's own code.
