# B2 Reserves: plan (24 December 2026, before any number of this folder was computed)
**Seen before:** everything in Round I (regulated.json, corrected.json, review3), SHRIX's .70 Sharpe and 12.6% fall after Ian (track 3), published yearly returns met while looking up facts. No price of a D fund below was read. Nothing dated 1 July 2025 or later enters a calculation; some web pages also print later figures, these are ignored.
**Units.** "Extra" = points a year above T-bills on the money in the sleeve; "whole account" = extra x sleeve share (reserve 40%). Errors: 91-day blocks (years for D1, 6 months for C). Data to 30 June 2025.
**Engine check first.** Made-up coin price with a basis worth 10% a year: engine must return the hand-calculated extra within .3 points; with a basis equal to T-bills it must not earn; with the entry rule and no basis it must stay out.

## A. Regulated reserve with real frictions (registered: A1, A2)
Signal as in Round I (5-session median of the yearly basis, in above 10%, out below T-bills, acts one session later, 16:00 New York, review3's panel). Money: 40% of the account ($4,000 / $20,000 / $100,000). Half in coin, half in cash. Whole contracts only, rounded down, coin bought to match the contracts exactly.
- Menu by launch date: standard 5 BTC (Dec 2017), micro .1 BTC (3 May 2021), micro ether .1 ETH (6 Dec 2021; standard ether 50 ETH Feb 2021), Coinbase nano .01 BTC (27 Jun 2022), Bitcoin Friday 1/50 BTC (30 Sep 2024, weekly, so four rolls a month: named, not used).
- Commission a side all in: standard $11, micro BTC $2.25, micro ether $.45, nano $.60 (assumption, no page found). Half spread: standard 1.5, micro 3.5, micro ether and nano 5 hundredths of a percent. A roll pays both sides again.
- Coin: before 11 Jan 2024 own custody, .10% + .02% a side + $5 a withdrawal; from then a spot fund, .25% a year, $1 minimum order, .02% half spread, using IBIT's real closes.
- Margin: exchange maintenance 43% to 2020, 35% in 2021 to Nov 2022, 26% after (public notices); broker asks 1.1 x 1.25 of it. When cash is below 1.1 x that share of the short at a close, contracts and coin are cut back to half. Hourly highs check for breaches inside the day.
- Interest: money needed as margin earns 0 on the first $10,000 and T-bills - .5% above; the rest sits in a T-bill fund (-.1%).
Two views: **as lived** (contracts that existed, dollar sizes fixed at the start of each year) and **today's scale** (all contracts exist, account shrunk with the coin price so that contracts weigh what they weigh at the June 2025 price). The second one answers whether to do it now.
**A1:** $50,000 account, today's scale, Dec 2017 to June 2025, extra above 0, p < .05. Reported also since 2022, double cost, and all accounts; clock 15:00 and 17:00; stress +15, +20, +25% overnight; margin 100% of the short.
**A2 remedies** (one setting each, for each account): (a) ETF + nano; (b) Bitcoin and ether half each; (c) quarter contract instead of month, with Deribit/Binance quarterly prices as stand-in for CME quarters, compared like for like with the month there; (d) cost-tied mark: in when (yearly basis - T-bill - coin fee) x 60/365 is above twice the round-trip cost, out when it is below minus one round trip; (e) coin 60 / cash 40. The registered A2 is all of (a), (b), (d) together at the $10,000 account, extra above 0. The smallest sensible account = smallest at which the extra beats .5 points a year on the reserve and one contract fits at the June 2025 price.

## B. MINT without a crypto exchange (registered: B1)
Coin dollars from Coinbase. Steps, each adding one change: (0) MINT rebuilt with review2's engine; (1) Bitcoin trend as fund: same rules, one book, daily 16:00 New York price, signal from the 15:00 price, .25% yearly fee, .05% + 2% of daily volatility a trade; (2) weekdays that are share-market days only; (3) idle half earns T-bills; (4) idle part earns reserve A ($50,000 frictions). Then 200-day rule, and 60% + 40% reserve. Also a remedy if weekends hurt: four 6-hour clocks during CME hours with micro futures, basis paid. Main number: gain in points at equal risk against MINT 2020 to June 2025; B1 claims "not worse than MINT by more than 1 point" = lower end of the 90% range above -1. Failure cost saved: MINT's average share on exchanges (50%) x .5, 1, 2% a year, both as average and in made-up histories.

## C. Catastrophe bonds (registered: C1; past data already looked at, so a lead at most)
Funds SHRIX SRRIX EGRIX CBYYX and the ILS exchange fund; public index years. Payouts repaired: any day with a value fall and later no payout record is compared with published yearly totals; missing payouts put on the ex-day so the year matches. Unsmoothing: Getmansky-Lo-Makarov MA(2) on months. Event windows: from the day before landfall to the lowest value in 60 days and to 365 days. Forward view = spread - expected loss - fee, not past average; tail = yearly loss model (event count Poisson, size Pareto capped) fitted to expected loss and to the listed events; 1-in-50 season from it. C1: extra of the fund with payouts above 0, 6-month blocks.
## D. Four other incomes, picked now for their reason (registered: D1 to D4, Holm over four)
Design years are shown first, the last block (from 1 January 2017; D1 seasons from December 2016) is the single test. No setting will be changed. Pass: last block above 0 after Holm, design block not negative, link with MINT below .3.
- **D1 Municipal closed-end funds in tax-selling season.** Private holders sell losers in December whatever the price. Funds: NEA NVG NZF NAD NUV MYI MQY MYD MUI MHD MVF VKQ VGM VMO IIM EIM PML PMF BLE BFK LEO DSM KTF IQI MUA. Buy at the close of the first session from 15 December the 8 whose discount to asset value is widest against their own 52-week average (asset values from Yahoo X...X; if missing: the 8 with the worst price change since 1 January); sell at the last close of January. T-bills otherwise. .2% a side.
- **D2 Front against middle VIX futures.** Hedgers overpay for the nearest month. Short 15% VIXY, long 30% VIXM, when VIX is below its 3-month version at the close before; else T-bills. Sized so that a doubling of VIXY in a night costs about 3%. Reset when 25% off; .1% a side; 3% a year borrow.
- **D3 Front against 12-month oil and gas.** Index money and private buyers sit in the nearest month and pay the roll. Short 20% USO and 20% UNG, long USL and UNL by the 60-day beta, monthly reset, .1% a side, borrow 2% and 4%.
- **D4 Cheaply issued convertibles and similar.** Companies pay for speed. CMNIX and ADAIX, half each, payouts checked.
## E. Why the basis fell (descriptive)
Monthly mean of the yearly basis above T-bills on: Bitcoin's 30- and 90-day return, log size of hedged-dollar coins (USDe and similar), leveraged funds' net short at CME (regulator's weekly table) and money in US spot funds. Levels and changes, Newey-West errors. Used only to set the forward figure: average since 2022 pulled halfway to zero if the trend is supported.
**Registered tests of this folder: 8 (A1 A2 B1 C1 D1 D2 D3 D4).**

## Amendment 1 (24 Dec, after the first run of a.py)
Seen: with the registered costs A1 is exactly 0, because half of a $20,000 reserve ($10,000) is less than one micro contract at the June 2025 price; $10,000 accounts lose .3 points a year with nano contracts; $250,000 earns +.8 (.3) on the reserve, +.1 (.1) since 2022.
1. *Fault in my engine:* in the "today's scale" view the contract size was reset at every roll, which charged false coin orders. Now the size stays as it was at opening. Both versions are kept in the record.
2. *Root cause of the small-account loss:* a fixed dollar commission and spread paid 24 times a year on a small contract. My rule charged two sides at each roll, but a contract that settles in cash needs no closing trade. New remedy (f): let it settle, sell the next one: one side. Shown beside the registered version; it can only be exploratory.
3. Remedy (c) as planned, once with the Binance quarter's own prices and once with its level matched to the CME month on the same days, so that only the saved rolls remain.
4. The breaking point is given as commission per contract and as account size.
A1 and A2 keep their registered definitions (two sides).

## Amendment 2 (24 Dec, before any D return was computed; fund list facts only)
- D1: Yahoo has both price and asset value for 18 of the 25 funds (missing MYD MUI MVF PMF BLE BFK KTF); the 18 are used. All still trade today, so failed or merged funds are absent.
- C: EGRIX is a global macro fund (Eaton Vance), not a catastrophe fund; it is dropped. Pioneer's interval fund XILSX takes its place. SHRIX with repaired payouts comes from track 3 (already above T-bills); I checked its years against published totals.
- B, added after its first run: the same rules at every hour from 10:00 to 16:00, to see how much is luck of the clock.

## Amendment 3 (24 Dec, after parts A to E; no price of the funds below had been read)
Seen: small accounts fail on contract size and on fixed dollar costs. **Remedy g, no contracts at all:** hold the spot fund and, beside it, a fund that is itself short CME Bitcoin futures (ProShares BITI, minus one times the day, since 21 June 2022; its fee, its rolls, its margin and the interest on its cash are inside its price). Any amount can be bought, no margin call can come.
- **A3 (registered, 9th test):** half coin (own custody to 10 Jan 2024, IBIT after), half BITI, Round I's signal, one session later, reset when the two differ by more than 5% of the sleeve or at a new year; .05% a side on each fund, $1 minimum; own custody .12%. $10,000 account ($4,000 sleeve), June 2022 to June 2025, extra above 0, p < .05. Payouts included and checked. Double cost and $50,000 beside it.
- Model of the fund (minus the futures' day + interest on its cash - .95% a year) laid over Dec 2017 to June 2025 only if it follows the real fund within .5 points a year.
- Same idea twice as strong (SBIT, minus two times, since April 2024) and for ether (SETH, minus one, since Nov 2023): shown, not registered.
Skill-free copies: the rule's own on/off pattern moved to random dates, 200 times, for A ($250,000 and $50,000) and A3.

## Amendment 4 (24 Dec, after the first run of g.py)
*Fault found and mended:* on days when futures trade and funds do not (share-market holidays) the first run counted the short fund's move as zero that day, and in the spliced version counted it twice. Those days are now left out once the real fund is used. First numbers kept outside the folder: $10,000 -1.24 (.57), $50,000 +.63 (.43). A3 keeps its definition.
Added as exploratory: "today's costs" (the coin is a spot fund at $1 an order in every year, no $5 withdrawal), a 10% band, and brokers without a minimum.

## Amendment 5 (24 Dec, after g.py was mended)
Seen: with a 5% band, a spot fund at $1 an order and the short fund, the reserve earns +1.7 (.6) a year at $50,000, +.9 (.3) since 2022. Found after five looks at variants, so exploratory. To do: (1) a second, separate short program for the real-funds-only stretch Jan 2024 to June 2025; (2) one and two sessions later; (3) part B again with this reserve in the idle part, giving a MINT that needs only an ordinary broker account; (4) the final series. Four fund hours (10, 12, 14, 16) are shown beside the single 16:00 book because MINT itself has four clocks.

## Amendment 6 (24 Dec, after h.py's first run)
Seen: the fund-only reserve moved with MINT by month (.40), which pure carry should not. Cause: between resets coin and short fund drift apart, so a rising price leaves a small net holding; bands from 1 to 10% gave anything from -.5 to +1.0 since 2022. From here the quoted figure is **carry with the pair put back daily, less the real cost of the 5% band**; the drift is left out as luck. $20,000 sleeve: +1.28 (.39), since 2022 +.68 (.22), instead of +1.68 and +.85. This series goes into part B's final table and out/daily.csv.
