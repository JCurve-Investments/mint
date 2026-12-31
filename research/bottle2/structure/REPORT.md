# Structural income: S1, S3 (coins), S4, S5
31 December 2026. Paper only, data to 30 June 2025. Points a year above T-bills unless stated; errors in brackets. Forms were written first (PLAN.md); every try is in LEDGER_structure.csv. PAYERS.md holds the table of who pays.

**Result: no new income passes. The one with a clear payer, the funding gap between Binance's two contracts, paid in 2020 to 2022 and has lost since 2023.**

| Id | Development | Examination | Verdict |
|---|---|---|---|
| S1a pair of contracts | +5.4 (1.9), of which 2021 +15.2 | +2.1 (1.0); fresh Nov 2020 to Jun 2022 +6.9 (2.4); from 2024 -.8 (.3) and -.9 (.3) | Real once, **rejected for today**: from 2024 a gain of +2 is excluded |
| S1b choose the dearer contract to short against spot | -.1 (.2) | +.3 (.2); Bitcoin -.5 (.2) | Cannot tell for coins, no for Bitcoin |
| S1c keep a holding in the cheaper contract | long +5.9 (1.9), short +.8 (.3) | long +2.5 (1.0), from 2024 -.4 (.4) and -.2 (.3); short +1.2 (.3), from 2024 +1.9 (.4) and +1.8 (.6) | Long: rejected for today. Short: **promising** for small coins, zero on Bitcoin and ether, so no use to MINT now |
| S3 coins against Bitcoin | Sharpe +.12 (.41) | +.67 (.33); from 2024 -.53 (.96) and -.22 (.54) | **Cannot tell** |
| S4 short both leveraged funds, 6% borrow | -.1 (1.1) | oil and gas -.3 (2.0); metals from 2024 -11.4 (4.2) | **Rejected** at 6% |
| S5 incomes on file | description | none | **No complement to E1 found** |

S1a's and S3's exam results are about two errors (p near .02 each). That does not survive Holm over the study, and both have the wrong sign since 2024.

## S1: why it paid, and why it stopped
- **Payer.** In 2021 borrowed dollar buyers paid 9 to 16 points a year more in the dollar contract than coin holders paid in the coin contract. The gap persists: link .36 (.03) with the next 30 days.
- **Why it stopped.** The average gap fell from 13.9 points (2021) to 3.1 (2023) and 3.3 (2024). While open since 2024 it brings about 3.6 a year. Costs take 1.0 and lost T-bills about 5. This is an economic limit, not a design fault.
- **Repair 1, resting orders (.02%):** -.5 (.2) and -.6 (.2) from 2024. **Repair 2, three dollars a leg:** +.4 (.7) and +.1 (.8). **Repair 3, no extra leg (S1c):** worked for longs only while the gap was wide. On E1's own Bitcoin weight it is +.37 (.25), all from 2021.
- **Weak conditions of Bitcoin, all coins:** sideways +.4 (.6), losing spells +1.8 (.9), declines with rallies +3.3 (2.6). It does not cost E1's weak spells, but 2021 carries it.
- **One account at one exchange** removes transfers between exchanges and most of the price risk: hourly closes differ by over 1% in .05% of hours. It does not remove wicks of one contract: Bitcoin 17%, ether 48%, DOT 99% inside single hours. The exchange liquidates on its mark price, which I did not have.
- **Coin contract.** It must be margined in coins, so the collateral needs its own hedge. Its funding is paid on fixed dollars, the other's on fixed coins. After a doubling the two no longer match and must be levelled (charged here).
- **Exchange failure takes everything.** An extra failure chance of about 6% a year on the money in use cancels even the full-period average. The present return is below zero before that.

**Two faults in the archive.** Eight dead contracts keep a frozen price; one (ZIL) produced a false 86 points in 2023. Rows are also repeated. I fixed both before the exam. The earlier FG-XFUND test read the same funding files and should be checked for them.

## S3: is it different from COIN-MOMENTUM?
Partly. Weekly link .46 with the 28-day cross-section, .41 with 56 days. But the cross-section did as well in the same cells (Sharpe .90 (.35)), and S3 keeps +4.2 (3.8) after it. That is not a separate source.
- All coins, all years: Sharpe +.29 (.35). Weak conditions: sideways +2.2 (9.9), losing spells +21.5 (9.1), declines -8.4 (8.0). The losing-spell figure is one of many looked at.
- A fixed short of coins earned nothing (-.05), so the result is not just coins falling against Bitcoin.
- Why it fails: 2024 lost 12.6 in the exam cells. Neighbours disagree between coin halves (168 days best in half A, worst in half B). That is what noise looks like.
- Adding half of it to E1 leaves E1's ratio at 1.36.
- No repair was run: no unused coins or years remain. Limit: true uncertainty and too little history.

## S4: what it really is
- Weekly gain = a constant + about 2 (2x funds) or 2 to 6 (3x) times (sum of the daily squared moves less the square of the week's move). It fits .55 to .98 in 10 of 12 pairs. So it is **a bet that days reverse inside the week: short of trends**. "Decay" pays nobody. Without reversal its average is zero; on gold it was +.3 a year.
- The true payments are the funds' fees, about 1% a year. Against them stand the borrow fee and the T-bill rate on the sale money, which a small account does not receive.
- **Break-even borrow fee** with the broker's margin rule: metals 3.7% (1.4), oil and gas 5.3% (1.4). With T-bills above 3% it loses before any borrow fee: -3.3 (2.5) and -1.8 (1.6).
- At 3% borrow: +.2 (1.4) and +1.9 (1.4), so not excluded there. At 10%: about -4.
- **Tail.** 12 and 13 March 2020: the junior-miner pair lost 44%, then 66%. My first test let that account live on; the margin rule corrects it (metals -2.8 (1.4)). Gas doubling in a day costs half the account. With the margin rule, single pairs fell up to 81%.
- **It does not help E1.** In gold's losing spells the oil and gas pairs lose too: -6.5 (1.4).
- **Repairs:** half the size -.8 (.6) and -.3 (.9); drift band and daily levelling are worse. Hedging one fund with the asset leaves about 1 point of fee against 3 to 10 of borrow.
- **Missing dead funds:** UGLD, DGLD, USLV, DSLV, UWTI, DWTI, UWT, DWT, UGAZ, DGAZ, the bull fund SHNY, and NRGU/NRGD before 2025. From memory, several ended in extreme moves, which would flatter my results.

## S5: do the filed incomes pay when E1 does not?
| Points a year | Sideways | Losing spells | Declines with rallies |
|---|---|---|---|
| E1 Bitcoin | -8.2 (4.0) | -28.4 (5.5) | -14.1 (3.7) |
| Funding part, 2020 on | +5.2 (2.8) | +4.7 (1.7) | +9.0 (4.0) |
| Funding part, 2022 on | +1.0 (.8) | +2.1 (.4) | +2.5 (.6) |
| Crash orders (10% of money) | +.9 (.4) | +.3 (.4) | +2.2 (1.8) |
| Equal share of all, 10% swing | +12.2 (8.6) | +7.1 (8.1) | +5.1 (8.5) |
| E1 gold | -.8 (2.0) | -10.4 (4.9) | -4.8 (3.1) |
| Equal share, gold's conditions | +15.8 (6.1) | +9.5 (6.0) | +5.0 (8.5) |

All 16 series, by condition: s5_out.txt.

- **The equal share is flattered.** These series were kept because their past was positive. The ledger believes .36 of it. Then a share of .3 adds +.2 on Bitcoin's weak days and +1.2 on gold's; at equal swing +.7 and +1.0 over all days. Unconfirmed.
- **Best in hindsight:** turn of the month in sideways Bitcoin (+9.8) and in declines (+11.9), sold Bitcoin volatility in losing spells (+15.4). Copies with shifted dates usually have a better "best" (12.8, 13.7, 17.5). So nothing is found.
- **No series pays clearly more when E1 is weak.** Largest difference: +.8 errors (Bitcoin), +1.2 (gold). Coin momentum, index dips and Bitcoin dips pay about 12 points LESS then.
- **Status in the ledgers.** Supported: T-bills, crash orders (plan .1 to .5 point). Leads: funding part, disaster insurance (SHRIX). Funding gap: past gap confirmed, profit after size costs cannot tell. Merger and floating-rate funds: bought market income, no edge claimed. All 11 track2 series: cannot tell.

## Detection
Planted effects were found in S1, S4 and S5. S3 is weaker: shuffled coins gave Sharpe -.34 (spread .33), planted ones +.59 (.42), so a Sharpe of .5 can be missed.

## Not checked
Mark prices, order books, real borrow fees and availability, portfolio-margin rules by date, dead funds. Funding before July 2022 is rebuilt from the premium index; it is noisy (link .75 with real payments by day) and reads too high in booms, so the 2021 gap may be understated. Half A before 2024 is development, never exam.
