# Challenger of Round II: separate engines (24 December 2026, written before any number of the mix)
**Which parts may enter.** Only parts whose record includes data not used to choose them, or whose income can be read from prices beforehand.
| Engine | Series | Why it earns | Standing |
|---|---|---|---|
| Trend | regulated MINT with the 200-day rule (reserves/), or MINT with it on an exchange (review2) | long moves of Bitcoin and gold | past only |
| Reserve | spot Bitcoin fund + short-futures fund | leveraged buyers pay for futures | lead |
| Crash orders | coin pairs, .1% an order, 10% cap; the 10% lies in dollars and earns nothing | forced sellers | confirmed on other markets |
| Catastrophe fund | SHRIX with payouts | insurers pay for cover | lead |
| Event bids | rule N, at most 100 contracts a fill | runaway orders in thin contracts | confirmed on later data, fills unproven |
**Fixed mixes.** CORE: 60% regulated trend, 20% reserve, 10% catastrophe fund, 10% dollars for crash orders. GROWTH: 90% MINT with the 200-day rule on an exchange, 10% dollars for crash orders. SMALL: CORE on $25,000 plus rule N's dollars, its cash taken from the reserve; only July 2024 to June 2025, since earlier contracts were few. No weight is tuned. Neighbours are shown for information.
**Two levels.** Past: series as recorded. Planning: MINT's trend cut to 14% a year at full size, the other engines at half their income (rule N at half and also void above 50 cents), exchange failure at 1% a year where money sits on an exchange.
**Compared with** MINT, MINT + 200-day, 60% MINT + T-bills, Round I's candidate; same days, T-bills on idle money; equal risk by scaling to the same daily swing above T-bills; 91-day blocks.
**Registered test (one):** CORE earns more than MINT + T-bills at the same swing, January 2020 to June 2025, one-sided. All parts but crash orders were seen on these years, so a pass is a lead at best.
**Map.** For each of AP's goals: best past mix of the engines (hindsight, called that), the same at planning level, and the chance over 5.5 years from blocks. Also the room rule (size falls as the room to a 5% or 10% limit shrinks) on CORE and GROWTH.

**Record note.** The commit of this plan failed silently (wrong folder in the command), so plan and first results are in the same commit. The plan's text above was not changed after the run. After the first run one fault in the SMALL table was mended: the line "none" still carried the daily noise of the bids, and the cash the bids need (up to $10,300) had not been taken out of CORE. The room rule was run as planned.
