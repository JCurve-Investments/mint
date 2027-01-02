# FACTS: slow facts on gold, days not minutes. Plan written before any link with later returns was computed (2 January 2027)
Seen before writing: coverage of files, and a clock check (clock.py, clock2.py): which minute fits each fund's closing price. HistData fits 16:00 New York in every year 2009-24 (middle daily change of the premium 1 to 6 bp). No later return was touched.
Barriers: 10 (public facts beyond a day), 9 (leave minutes, go to days), 16 (who trades is unseen).

## What is new against every earlier test found
- **bottle2 I1-R1**: GLD's premium, next 5 days, +.066 (.033) and +.078 (.041). Gold only; author asked for another fund. New here: seven funds never read, prices of the SAME minute from HistData.
- **resolve153 GBTC-MOOD**: metal trusts, next 21 days: a high premium went with HIGHER metal, +.061 (.030), sign opposite to its plan. Fault: the metal was the 13:30 future settlement and the trust the 16:00 close, so the "premium" held 2.5 hours of price moves. New: both at 16:00, next 5 days.
- **barrier/payers M1**: the gap closing (trust against metal). Here: the metal itself.
- **p226 FG-GOLDPREM / X-INDIA**: weekly World Gold Council premiums, 20 days. GOLDBEES and 518880 were used once as a check on a 4-week change. New: funds of six places at the local closing minute, level, 5 days. Japan, Germany, London, Sydney, Hong Kong never used.
- **GOLD-G7, EW in p226/mind**: equal votes of trend, rates, dollar, crowding, calm. G7 "would reopen if its parts without trend show a gain". New: no price trend, and the later facts (flows, fund premium, local premiums, night buyers, trend funds' coming trades), on 5 days.
- **CAUSES no. 3** (Chinese closures): proposed 31 December, never run. **First notice day**: not found anywhere.

## Common rules
Clue for a premium p (log fund price less log metal at the same minute): z = (5-day mean less past 250-day middle) / past 250-day swing, clipped at 6. This is R1's later form. Known at the close of day t, return counted from the close of t+1 to t+6, so a stale or wrong print on day t can't enter. Shown: one more day late; net of past 1, 5 and 20-day moves; halves; the same clue on next day 0 (impossible entry, shows the mechanical fault).
Link = rank link. Errors: 1,000 draws of calendar months, all markets drawn together. Two-sided p, normal. Holm over all main tries incl. second designs. Nothing after 30 June 2025 (minutes end 21 March 2025).
**Years.** F1, F2, F4 are funds never read for this question: all years are the test, opened once, form fixed from elsewhere. F3: read once with a fault. F5: gold's years were all seen and the clues are survivors (rejected ones are left out), so F5 on gold flatters; best word possible "promising". F6, F7: prices seen, dates never used.
**Pass mark of a clue:** expected sign, above two errors, Holm under .05, and alive one day later. **Worth:** E1's gold position x (1 + .5 x clue clipped at 1.5), cap 1, one day late, .05% a unit (fund), then doubled, both scaled to E1's swing, points a year on the gold half and on whole MINT (half Bitcoin, half gold), months drawn in blocks of three. Needed: +.5 point above two errors. Random shifted copies of the clue (200) beside it.

## Main tests (7)
| id | test | sign | power |
|---|---|---|---|
| F1 | Silver: SLV against silver at 16:00, silver (SLV) next 5 days, 2009 on | + | error about .038: sees .076, the size found in gold |
| F2 | Six currency trusts (FXE FXB FXY FXA FXC FXF) against the spot rate at 16:00, pooled mean link with the next 5 days of the same currency in dollars. Payouts: last paid amount built up evenly to the next one | + | error about .02 |
| F3 | Small holders' mood: PHYS against GLD, PSLV against SLV, CEF against 1 oz gold + 45.4 oz silver, SPPP against PPLT and PALL, all 16:00; next 5 days of the METAL; mean of 4 links | + (same hurry) | .03 |
| F4 | WHO buys: gold funds of six places at their closing minute against world gold in local money: Japan 1540, China 518880, Germany 4GLD (17:35), London PHAU, Sydney GOLD.AX, Hong Kong 2840. Equal mean of the z (at least 3 places), next 5 days of GLD | + | .038 |
| F5 | Pooled reading of nine old clues, below | + | .037 |
| F6 | Forced by date: speculators who hold long futures and can't take bars must leave before first notice day (last business day before the delivery month). Window: 5 sessions ending the day before it. Size: net speculators' share against three years, known from the Monday after the report. Link of size with the window's return in gold, silver, copper, platinum, palladium futures, mean of 5, 2001 on | - | about .05: weak |
| F7 | Forced by date: Chinese exchanges raise margins and shut for a week (New Year, October), holders cut before and return after. 5 sessions after the closure less 5 sessions up to the last Chinese day; gold, silver, copper, equal swing, 2004 on. Closures read from gaps in the Shanghai index calendar | + | about 42 cases: weak |
South Africa's fund was dropped for stale prices (its best minute is an hour before the close), Turkey's fund gives no history at Yahoo, India (GOLDBEES, rupee rate only daily, duty jumps) is shown only: its old sign is the opposite one.
Platinum and palladium: no minute price can be reached. Shown instead: GLTR (gold, silver, platinum, palladium basket) against GLD, SLV, PPLT, PALL at 16:00. Also shown: IAU and SGOL (gold again), SIVR, SPY, QQQ, USO and BNO against the front oil price, country funds EWG EWU EWQ EWJ against the foreign index that still trades at 16:00 (year's middle replaced by 60 days because of payouts), Tokyo and London silver funds.
Jumps of a premium above 25% in one day are splits or wrong prints: the level is re-set.

## F5: the nine clues and signs as written then (all "cannot tell"/"inconclusive"/"promising", none rejected)
1 real yield fell over 3 months + (GOLD-MACRO); 2 dollar index fell over 3 months + (GOLD-MACRO); 3 speculators crowded - (GOLD-COT); 4 VIX high + (TM-GOLDFAC; its calm part is GOLD-CALM, rejected, left out); 5 China premium + and India premium - , level and 4-week change, 7 days late (FG-GOLDPREM); 6 trend funds' coming trades + (TRENDFUND-GOLD); 7 bars into GLD beyond price, 5 days + (I1); 8 GLD's premium + (I1-R1); 9 sixty days of night less day + (I4 repair).
Left out: price only (GOLD-MOM12, GOLD-DIPS: E1 holds trend), blends and learners made of the same parts, the futures premium (no sign was written). Each divided by its own past 500-day swing (not centred again where the old form was centred), clipped at 3, equal mean of those present (at least 5), no weights. Period 2006 on.
Sister metals (silver, platinum, palladium): clues 1, 2, 4 and own 3, 6, 9. Mean of 3 links. Shown.

## Second designs
After a failure: cause, root, one different design each where data allow, written under "After the seal" before it is run.

## After the seal (second designs; each written before its own first number)
State: F1 +.051 (.028), F2 +.034 (.016), F3 +.018 (.018), F4 +.076 (.033), F5 +.076 (.029), F6 +.014 (.042), F7 +.006 (.224). None passes Holm. Shown: of the places in F4 Japan's 1540 carries most, +.109 (.035); Tokyo's silver trust 1542 +.118. Funds that dealers can redeem at will (IAU, SGOL, London, Sydney) show nothing.
**S1 (after F1/F3/F4).** Cause: where a dealer can turn the fund into bars the same day, the premium is a few hundredths of a per cent, mostly the size of a tick. Root: only where the seller of last resort is slow does the premium show who is in a hurry. Japan's Mitsubishi trusts (bars in Japan, redemption slow) are such a place. Fresh exam, never read: platinum 1541 and palladium 1543, same clue, next 5 days of PPLT and PALL, mean of 2 links, sign +, one look. No minute price of these metals exists here, so world metal = PPLT/PALL at the New York close BEFORE the Tokyo day; the premium then holds one night's move. That adds noise, and past moves are taken out in the main number (net of 1, 5, 20 days; plain link shown). Entry from the close of t+1 as before. Error expected .045: weak, sees .09.
**S2 (after F6/F7).** Cause: dates known to everybody move nothing. Root: force comes from losses, not from calendars. Design: speculators' estimated open loss: net share of open interest N (report public, Monday) x gap between price and the average price of the last 13 weeks weighted by position changes in the direction of N; in loss u = -sign(N) x loss size, in profit 0; divided by its own 3-year swing. Losing longs must sell (price goes on falling), losing shorts must buy. Five metals, next 5 days, sign +, daily, 2001 on.
**Japanese trusts as a small book** (only if S1 holds). Tries for Holm: 9.
**Fault repair in the money reading of F4 (after its first money number, -1.12 (1.15)).** Foreign funds lose about .4% a year in fees, so the clue sits below zero almost always (middle -.72, swing .29) and my sizing simply held a third less. The rank link is not touched. Repair: take the clue's own past mean away before sizing. Both numbers are reported.
**Shown after looking:** each clue as a small book of its own (long or short by the clue, 10% swing, .05% a unit, then double), and beside MINT at a quarter of its swing.
