# Prediction markets as income: plan (written 24 December 2026, before any outcome was compared with any price)
Paper only. No account, no order, no registration. Whether a person outside the US may use the venue is unknown here and is not judged.
**Seen so far:** the results of about ten single contracts printed while testing addresses; published summaries of Bürgi, Deng and Whelan (takers -32%, makers -10%, contracts under 10 cents lose 60%, makers at 50 cents or more +2.6%, sample 2021 to April 2025). These overlap my later block, so the later block is new to my rule but not to the literature.

## Data
Public trade tape (price, size, which side took), 28 June 2021 to 30 June 2025, whole, by time window with an end date. Result, open and close time and volume by contract name. `/historical/markets` ignores date limits, so it is asked only for names whose own date (YYMONDD, YYMON, YY) lies before July 2025; names without a date, or with a later one, are left out whatever their result; rows closing on or after 1 July 2025 are dropped unread. Block trades left out. Hourly candles (bid, ask) for samples only. Categories from `/series`.
**Split:** design = closed to 30 June 2024. Single look = closed 1 July 2024 to 30 June 2025, opened once after the rules below are frozen in FROZEN.md and committed. If the design block is thin in a category, that category is frozen from its broad class or dropped, never tuned later.

## Costs
Taker .07 x p x (1-p) a contract, order total rounded up to the cent (index series paid half; I charge the full rate). Maker: none known until spring 2025, and only in some series after; I charge .0175 x p x (1-p) on everything from 1 April 2025, and as a stress on all dates. Second stress: double fees plus 1 cent worse price for takers. No interest in the main result (interest began 10 October 2024 and is for US residents); shown apart.

## Tests (five registered)
A *long shot* is the side costing c cents or less. A trade in which the taker bought the long shot shows the real ask; one in which the taker bought the favourite shows the real price of the favourite.
1. **Map** (descriptive): taker and maker profit per contract and per dollar at stake, by cost band (1-5, 6-10, 11-20, 21-35, 36-50, 51-65, 66-80, 81-90, 91-95, 96-99), category, hours to close. Weights: each contract-side-band once, and by contracts traded. Errors clustered by event, and by closing day.
2. **T: taker favourite.** Signal = a taker trade in the chosen favourite band and time window; entry = the next trade on the same side within an hour, at its price, size at most 25% of it; held to settlement.
   **M: resting seller of long shots.** Each hour, for contracts with a long-shot purchase in the last 24 hours at price q inside the band, an order to sell that long shot rests at q for one hour. *Strict fill:* only if someone pays more than q in that hour; size at most 50% of what traded above q. *Touch fill* (reported beside it): 10% of what traded at q or above. Verdict on strict.
   Design choices allowed: band limit (5, 10, 20, 35), hours to close (all, under 24, over 24), categories with at least 300 events. Chosen by the lower end (mean less one error) of profit per dollar at stake. 
3. **S: whole sets.** Exclusive brackets, hourly bids of the same hour: sum of bids less fees above 1; sum of asks plus fees below 1 (only sets that cover everything). 60 events a family drawn by a fixed seed, families = the most traded daily bracket series. Then count by size traded in the next hour.
4. **B: Bitcoin contracts** against a fair value: Binance minute close, volatility from the last 24 hours and 7 days, past scaled returns for the tails, settlement at the contract's closing minute. Buy (taker at the next trade; or resting) when price is off by more than fee + k cents, k in (2, 4, 6) chosen in design.
   **W: weather** the same way, if a free archive of forecasts issued before the event answers.
5. **Portfolio** from the frozen M or T rule: stake per event at most 1% of the account, per closing day and category at most 5%, size limits as above, $10,000 and $100,000, daily profit at settlement, worst fall, yearly return, and money tied up; edge shrunk by half (or by reliability if lower) for the forward figure; correlation with MINT only if a MINT daily file is at hand.

## Controls
(a) Same trades, outcome drawn at random with the traded price as the true chance: must give minus the fee. (b) Planted: outcomes drawn with long shots 2 cents worse than price: must be found. (c) Random side at the same prices.

## Power
Selling a 5 cent long shot swings 22 cents a contract, about 23% of the stake. An edge of 1 cent (1% of the stake) needs about (2.8 x 23 / 1.05)^2 = 3,800 independent bets to be seen 4 times in 5; .3 cent needs 40,000. The design block has tens of thousands of contracts but fewer independent days, so .5 to 1 cent is about the smallest edge that can be settled.

## Pass marks
*Confirmed:* later block, after cost, day-clustered, Holm-corrected p below .05 over 5 tests, positive with the stress fees, positive without its best 5 days. *Lead:* right sign in both blocks and p below .10 uncorrected. Otherwise *cannot tell* or *no* (upper 95% end below .5% of stake a bet).
Failures are traced to fee, spread, adverse selection (strict against touch fill) or size, with at most three aimed remedies.

## Amendment 1 (24 December, after the first design map; later block not opened)
Seen: the design map, the Bitcoin and set tables on design data. Fault found: "each contract-side-band once" with the *mean* price of all its trades in the band looks ahead (a loser drifts to 1 cent inside the 1-5 band while its chance was fixed at entry); it made long shots look 1.4 cents too cheap. Corrected to the first trade in the band. Rules T and M are not touched: they count each bet at the price when made.
Weather model (W): both free forecast archives tried (Open-Meteo, Iowa mesonet) are refused by this network. W is not run; it counts as missing evidence and the family stays at 5 tests.
Bitcoin contracts start in March 2024, so design for B is only 3.5 months.
