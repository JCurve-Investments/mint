# Structural income: forms written before any result (31 December 2026)
Paper only. Every file is cut at 30 June 2025. Development = coins of half A (md5 of the name even) before 2024. Examination = everything else, opened once per hypothesis; cells (half A 2024+, half B before 2024, half B 2024+) are shown apart. S4 has no coins: development = gold, silver and miner pairs before 2024; examination = oil, energy and gas pairs (all years) and all pairs from 2024. Errors: months as blocks (S1, S3, S4), quarters as blocks in the weak conditions (the labels are set by quarter). Return above T-bills unless stated.

## Already seen, so not fresh
- resolve153 FG-XFUND ran 46 coin-margined/dollar-margined pairs, July 2022 to June 2025, 7-day gap in at 10%, out at 2%: -2.4 (.4) a year since 2023. It left out price gaps, the years before July 2022, the choice between contracts, and routing. My 2024+ cells for S1 are therefore "seen in kind". Fresh for S1: November 2020 to June 2022, where funding is rebuilt from the published premium index.
- COIN-MOMENTUM (28 days, neighbours 14 and 56 lose) covers the same coins and years as S3.

## S1 (Binance, 49 coins with a coin-margined contract)
Funding payments: real from July 2022; before that rebuilt = time-weighted mean premium of the 8 hours + clamp(.01% - premium, +-.05%), checked on the later real payments. Decision at 00:00 UTC on payments up to that moment; fills at the opening price of the 01:00 bar on both contracts; price gap between the contracts counted; daily gains 01:00 to 01:00. Taker .05% a leg, resting .02%. Upkeep: a coin-margined contract keeps a fixed dollar size, the other a fixed number of coins, so both are brought level after each 20% move (.2 x 2 legs x fee).
- **S1a pair (primary).** Clue: mean gap over 30 days, a year. In at 6%, out under 1% or at a change of sign. Long the cheaper, short the dearer. One dollar of capital per dollar of each leg, so T-bills are given up in full; three dollars a leg per dollar shown beside it. Equal money per listed coin.
- Neighbours: 7 days 10/2 (the old form); 30 days 3/0; 30 days 10/2; 14 days 6/1. One more day of delay. Placebo: gap of another coin.
- **S1b choice.** Coin bought in the spot market, short in the contract with the higher 30-day funding (change over when the other is 3% better), in when that funding beats T-bills by 3%, out when below T-bills. Judged as the DIFFERENCE from the same rule with the dollar contract only.
- **S1c routing (repair with no extra leg).** A holding MINT has anyway sits in the cheaper contract; change over (2 fills) when the other is 3% a year better over 30 days. Saving against always the dollar contract, for a long and for a short, on Bitcoin (E1's own weight) and coins.
- Payer check: rank link of the 30-day gap with the next 30 days' gap; size of the gap by year and in the weak conditions.
- Useful size: +2 points a year on the money used. Plant: 5% a year added to the gap of random 60-day spells.

## S3 (coins against Bitcoin)
Universe each month: Binance USDT spot pairs, dead ones kept to their last bar, no stable, wrapped, fiat or leveraged tokens; at least 200 days of life; the 30 largest by 90-day median dollar volume. A silence over 5 days starts a new coin (Luna). Ratio x = log(coin/Bitcoin).
- **S3 (primary).** Score = mean over 28, 84, 168 days of clip(move / (60-day swing x root days), -1, 1). Long coin and short Bitcoin in equal dollars when positive, the reverse when negative; size score / swing of the ratio; Mondays, filled at the next day's close. Book scaled to 10% a year by its past 90 days, gross at most 3. Costs .10% a side coins, .05% Bitcoin; funding of the real contracts on both legs where they exist, else shorts pay and longs pay 10% a year.
- Neighbours: only 28, only 84, only 168; 15 coins; 60 coins; one more day. ETH/BTC, SOL/BTC and 8 other large pairs alone.
- Compared with cross-section momentum (28 and 56 days, rank weights, same coins, costs and scaling): link, and what is left after it.
- Same measure in Bitcoin's three weak conditions. Useful size: Sharpe .5. Plant: a drift with a 60-day life giving the ratio Sharpe .8 on a randomised panel.

## S4 (pairs of leveraged funds)
Short .5 of the account in each fund, account in T-bills, no interest on the sale proceeds. Borrow 3, 6, 10% a year on the value short; .10% a side trading.
- **S4 (primary).** Back to equal every Friday's close, 6% borrow. Other: daily; monthly; when the two legs differ by 10% of the account.
- Pairs asked for: UGL/GLL DGP/DZZ UGLD/DGLD SHNY/DULL; AGQ/ZSL USLV/DSLV; NUGT/DUST JNUG/JDST GDXU/GDXD; UCO/SCO UWTI/DWTI OILU/OILD; GUSH/DRIP ERX/ERY DIG/DUG NRGU/NRGD; BOIL/KOLD UGAZ/DGAZ. Missing ones are listed.
- What it is: regress weekly gain on (sum of daily squares - square of the week's move) of the asset; split into path, fund fees and borrow. Worst week and month, one-day shock replay (gas x2, silver +-30%). E1's weak conditions of gold.
- Useful size: +3 points a year. Plant: 6% a year added.

## S5 (incomes on file)
Each series as filed, scaled to 10% swing a year over its whole life (track2 is so already); average in all days and in each weak condition of Bitcoin and of gold, block error by quarters. E1's parts on the real past: trend, crash orders, funding, T-bills. Fixed share: added to E1 at 10 to 100% of E1's money at the 10% scale, financed at T-bills. (1) No choosing: equal share of all series that exist. (2) Hindsight: best single one in each condition, labelled as such, next to the best of 12 copies with their dates shifted. Status from the ledgers.

## Limits set beforehand
Bitcoin has 39 quarters, so a weak condition holds 6 to 14 quarters: only large effects can be seen.
