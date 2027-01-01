# Track B plan. Written 1 January 2027 before any result (only file lists, dates and ticker names were looked at)
Paper only. Nothing from July 2025 on is read: requests end 30 June 2025, files are cut on arrival.

## Searched first (research/ and the 338 entries)
- Wrappers: GBTC-MOOD used PHYS, PSLV, SPPP, CEF and coin trusts to forecast the METAL or COIN. P6 traded share and bond closed-end funds. "Cheaper gold" used the PAXG token. Nobody traded the gap of a metal trust. New.
- Dated contracts: CARRY-K2 always held coin and sold the quarter instead of the perpetual; G1 sold CME months. Nobody set dated against perpetual without a coin, both directions. S1a set two PERPETUALS with different collateral against each other: no end date. New.
- Gold financing: one line in engines/econ ("returns about cash"), never measured.
- Weekend: token against gold, and coin moves. Never the price of time (dated less perpetual). New.

## Errors and marks
Errors: totals of calendar quarters for slow series (months if under 4 years), spread over root n. Pass = above two errors net of cost in the exam, still above zero at double cost, and not resting on one year. Holm over the nine main numbers (M1a, M1b, M1c, M1d, M2a, M2b, M3, M4, M5). Every form tried goes in LEDGER.csv.
Return basis: points a year ABOVE T-bills. Money tied up earns no T-bill unless it truly can: dollars at an exchange earn 0, so the T-bill rate is charged on them; stock bought for cash is charged the T-bill rate; money from short sales earns nothing for a small account.

## M1 Metal and coin trusts (payer: holders who cannot redeem)
Gap g = ln(trust / reference) at the same 16:00 New York close, splits and payouts corrected. Gold: PHYS against GLD. Gold+silver: CEF against ounces 1 gold + 45.4 silver (GLD, SLV), my memory of its holdings; an error moves the level only slowly. Silver: PSLV against SLV. Platinum+palladium: SPPP against PPLT and PALL (weights by past regression of 250 days, before the day). Coins: GBTC, ETHE, ETCG, LTCN, BCHG against the coin at 16:00, until the day before conversion for GBTC (10 Jan 2024) and ETHE (22 Jul 2024).
Normal = median of g over the past W days ending the day before. Spread s = its standard deviation over the same days. Enter when g < normal - max(k*s, 3*cost). Leave when g >= normal. Seen at close t, traded at close t+1 (main). Same-close is a side reading.
Grid on PHYS to end 2017 ONLY: W 60,120,250; k .5,1,1.5 (9 forms). Choose the cell with the best average of itself and its neighbours. Then frozen for everything else.
- **M1a (main):** PHYS for E1's gold, 2018 to June 2025: gain = E1's holding x (PHYS less GLD) while in the trust, less switching. 
- **M1b:** long trust, short the fund, PHYS and CEF, 2018 to June 2025, equal money. Borrow fee .5% and T-bills lost on the money. Also: gold future as hedge.
- **M1c:** silver (PSLV) and platinum (SPPP), all years, as holder's switch (the same arithmetic as M1a with holding = 1): the independent replication.
- **M1d:** the same rule on the coin trusts (holder's switch), all years.
Cost of one switch (both legs, half spreads + fee): PHYS .05%, CEF .08, PSLV .10, SPPP .30, coin trusts .40 (OTC). Double shown.
Power: if the gap strays by .5% and half returns, 5 trades a year give about 1.2 points a year on the gold held, error about .4: visible. On MINT a quarter of that.
## M2 Fixed against floating (payer: whoever wants a known cost of borrowing)
Dated contract D and perpetual P, same exchange and collateral. Fixed = ln(D/P)/T. Floating = funding. Position A = short D, long P (collect fixed, pay floating).
Prices: hourly, daily step at 01:00 UTC, trade one hour after the signal. Nearest contract with 14 or more days; roll at 7 days to next with about 90+.
- **M2a:** A always. **M2b:** A if fixed less past-N-day mean funding > h, the reverse if < -h, out when the sign flips. N 7, 30; h 4, 8 points: 4 forms, developed on BTC and ETH dollar contracts, 2021 to 2022; exam 2023 to June 2025 there. Fresh: eight coin-margined coins (ADA BCH BNB DOT LINK LTC XRP SOL), all years, funding from real files after July 2022 and rebuilt before.
Cost .05% a leg a trade (taker), double .10; resting .02 as a side reading. Money: 50% of one leg stands at the exchange, charged T-bills.
## M3 Gold's own financing (payer: buyers of gold with borrowed money)
Implied rate from two contracts settled at the same minute (front month GC=F and December 2025 to 2028), and from front against spot at 13:30 New York (15-minute spot file). Less T-bill. To earn it: own the cheapest fund (fee .10% a year), sell the future, instead of T-bills on idle money. Cost .01% a side + .005% roll x 6. Margin 10% in T-bills, no loss.
Main: net points above T-bills, 2018 to June 2025; before = description. Side: only when the implied rate is over .5 above the bill. Silver as copy.
## M4 Same coin, same day, two kinds of money (payer: coin holders who want to borrow or hedge without selling coin)
The dollar-margined and the coin-margined contract with the SAME delivery hour must end at the same index. g = ln(U/C). Enter once per contract at the first 01:00 UTC with |g| annualised > h (4, 8) AND |g| > 2 x entry cost .10%, 14 to 120 days left, buy the cheap, sell the dear, hold to delivery (fee .015% a leg). Money: 50% of a leg on each side, T-bills charged; coin collateral must be hedged by the leg itself. BTC and ETH. Develop to end 2022, exam 2023 on.
## M5 Lender of closed hours (own idea; payer: weekend traders who push the price of time while bank desks and CME are shut)
b = ln(D/P) of the contract nearest to 90 days. Change from Friday 20:00 UTC to Sunday 20:00 UTC. If |change| > .10%, take the opposite at 21:00, out Monday 20:00. Control: the same on Tuesday to Thursday. BTC, ETH dollar contracts develop to end 2022, exam later; eight coins fresh.
Cost .05% x 4; resting .02 x 4 as a side reading.

After a failure: cause, root, ONE different second design, written below as an amendment before its run.
Link with E1, gain at equal swing for MINT, rare losses by arithmetic, and years are given for every form that passes its first look.

## Freeze M1 (after development on PHYS to end 2017, nothing later read)
Neighbour average, next-close trading: W250 k.5 = 1.99 (best), W120 k.5 1.77, W120 k1 1.71, W60 k1 1.67, W250 k1 1.56. **Frozen: W 250, k .5.** Warning from development: the gap strayed 1 to 3% in 2010-13 but only .25% in 2014, 2015 and 2017, so the exam is likely to pay less than 2.0.

## Amendment 1, M1 second design (written after the M1 exam was seen; so it can only be "promising" at best)
Cause: since 2018 the gap of PHYS strays little and a day's wait gives half away; the hedged pair also pays T-bills and a borrow fee. Root: the payment is for standing ready in stress, not for daily noise. Coin trusts show the anchor: without a right to redeem the gap has no floor (fail).
Design two, "stress desk": only large gaps (W 250, k 2, and at least 1%), four redeemable trusts (PHYS, CEF, PSLV, SPPP), long trust, short the FUTURE of the metal (no borrow fee; the future's premium repays the T-bill on the money, M3 measures it; taken as equal here). Leave at normal. Next-close trades. Points on the money of a desk that keeps a quarter for each trust. Development to end 2017, later 2018 on; one run, no grid.

## Freeze M2 (development 2021-22 on BTC and ETH dollar contracts)
Collecting fixed lost 4.6 (3.7) a year gross: floating cost MORE than fixed. So M2a is frozen with the OTHER sign: long the dated contract, short the perpetual, always (the payer is the borrower who wants to leave at any hour). M2b frozen at N 7, h 8 (best after costs, +.2).

## Amendment 2, M2 (after M2b's exam: BTC ETH 2023 on +2.0 (1.2), eight fresh coins +2.9 (1.4), nothing left at double cost)
Checks on M2b as frozen: a whole day of delay; only days when the dated contract traded over $1m; the two directions apart; price part and funding part apart; size.
Cause: it trades about 25 times a year because 7-day funding is noisy. Root: costs are paid per trade, the payment is paid per day. **Design two (hold to delivery):** at 01:00 UTC with 30 to 120 days left, if |fixed - 7-day funding| x time left > .6% (three times the .2% of a full turn), take that side and hold to one hour before... delivery, where both sides end at the index (delivery fee .015%, perpetual sold at .05%). One entry per contract. Same split: BTC and ETH dollars 2021-22 only to see that it works at all, no grid.

## Freeze M4: h 4 (11 trades in development, +.34% (.11) each; h 8 had only 4, all early 2021). Nearly all gain is 2021.
M5 development: gross +.09% (.06) a weekend against .20% cost. It cannot pass; the exam is opened only to read the gross size and the control.

## M3 note before reading further
Yahoo's front month was the contract already in delivery from about 2014 to 2019 (no slope at all, 2018 checked day by day), so these years cannot be read. The spot file is sound (against GLD it drifts by exactly GLD's .40% fee every year). Reading limited to 2020 to June 2025. This breaks the plan's "2018 on".
**Design two for M3 (stress):** own the fund, sell the nearest future only when the future stands more than .5% above spot + bills (T = days to the 27th of the month), out below .1% or at the month's end. Cost .04% for the round. 2020 to June 2025, no grid.
## M5 design two
Only weekends with a change above .6% (three times the cost), eight coins and BTC, ETH. Data already opened, so at best a lead.
## M4 design two
None: the gap itself is gone (mean size .10 to .15% since 2022, below a .13% cost plus T-bills on 50 days). A rule cannot bring it back.
M3 design two, repair before use: the first run is VOID (Yahoo's front month jumps to a contract one or more months later, which looks like stress and is not). Same idea with a contract whose date is known: December 2025 (from 2020) and December 2026 (from 2021): excess = ln(F/spot) - Treasury of equal length x T, in per cent of price; sell when it is .5 above its median of the past 60 days, out at .1. Trade next day.
