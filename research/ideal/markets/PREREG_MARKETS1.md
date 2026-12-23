# MARKETS-1: does a sign at the buy separate rises that last from rises that fade, across many markets?
Registered 23 Dec 2026 before any result. AP asked for the best possible attempt at fake rises; other markets are for study only, MINT trades only Bitcoin and gold. Data end 30 Jun 2025.
**Prior tries, counted:** FILTER-1 0/8 (Bitcoin and gold, 13-24 clues); REV-2 0/4 on 27 markets (vol regime, distance from high and similar); COINS-1 0/1; CLONE-2S 0/2. The signs below were not in those tests in this form. Similar price data have been looked at before, so a pass still needs forward confirmation.
**Buys (MINT's own rules, daily closes, buy at the signal close, sell at the first close where the rule turns off):**
- Coins: 30-day return > 0, on USDT pairs from Binance's archive incl. delisted; a buy counts if the coin was among the 30 most traded (90-day median volume, known at the previous month end, ≥200 days old). A coin is split where trading stops ≥3 days; a trade open at the end of its data closes at the last price. 2018-2025H1. Cost 0.15% a side.
- Other markets: 50-day average > 200-day average, on 41 futures, share indexes and currencies (Yahoo; no gold), 2000-2025H1. Cost 0.05% a side.
**Two signs, one fixed setting each:**
- S1 company: at least half of the other markets in its group are also rising. Coins: the 30 most traded, over 30 days. Others: its own sector (metals, energy, grains, softs, livestock, bonds, shares, currencies), over 100 days.
- S2 long tide: the 200-day average is higher than it was 20 days earlier.
**Four tests** (2 signs x 2 groups). Fade = net result ≤ 0. Result = net log return / (60-day daily volatility x sqrt(30)), clipped at ±10. Standard errors clustered by calendar month.
- M1: buys without the sign fade ≥10 points more often, one-sided p < 0.05 after Holm over 4.
- M2: buys without the sign made ≤0 on average (otherwise skipping them loses money).
- M3: right direction in ≥2/3 of years with ≥20 buys and both kinds present.
- M4, at home: on MINT's own daily rule (Bitcoin for coins, gold for the others) the direction is right and skipping keeps ≥90% of the total result.
A sign is used in version 1 only if all four hold. Upper 95% bound < 10 points = a firm no on M1. No other settings will be tried.
## Outcome (23 Dec 2026, scored once): 0 of 4 pass
Coins 2,508 buys, 125 markets; others 757 buys, 41 markets. Gap = extra fading without the sign, points (95% range), Holm p.
S1 coins 4.9 (-1.7 to 11.5) 0.25; S2 coins -1.2 (-9.3 to 6.9) 0.61; S1 others 3.9 (-4.5 to 12.4) 0.36; S2 others 6.5 (-1.8 to 14.7) 0.25.
M2 fails in all four: buys without the sign still made money on average (+0.04 to +0.10), so skipping them loses profit. Only S2 on coins is a firm no (upper bound < 10). Lead only: S2 on others, right in 16 of 21 years.
Limit: Yahoo futures are unadjusted front contracts; roll gaps distort some commodity trades.
Checks (check.py): card titles all inside the allowed window; independent count of ETH buys 90, 65.6% faded; with a planted sign the test finds a 15-point gap in 99% (coins) / 93% (others) of runs, a 10-point gap in about half (the sign is planted independently per buy, which is easier than a real, clustered sign).
