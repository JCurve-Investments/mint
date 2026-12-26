# P226 mind: plan for 48 entries (written 24 Dec 2026, before any outcome of this project was computed)
Paper research. Nothing dated 1 July 2025 or later. Seen before writing: old reports, the assignment, bench.py, data coverage. No clue below was compared with a price by this team before this file.
## Shared machinery (settings from first principles, one set for everything)
- **Clue panels, known at the end of day d (UTC), used from the bench's next step.** Values enter by their publication time (engine store `available_at`; CFTC Tuesday counts from the Monday after; network data 2 days late).
  - **BTC panel (2014-10 on), fixed sign:** trend (28/91/182-day, +), 50/200 (+), week (+), calm (+), attention = volume 7/182 (+), funding 7 d (-), open-interest growth 28 d (-), option premium over realised volatility (+), shares 5 d minus fear 5 d (+), shares 3 months (+), VIX calm (+), dollar 3 m (-), real yield 3 m (-), exchange inflow (-), addresses 28/182 (+), hash recovery (+), miner issuance (-), MVRV (-).
  - **Gold panel (2001 on):** trend 1/3/12 m (+), 50/200 (+), week (+), calm (+), VIX calm (-), dollar 3 m (-), real yield 3 m (-), speculator crowding (-), shares down/fear up 5 d (+), war-risk 7/182 (+), GLD volume 5/126 (+), shares 3 m (-).
  - **Pool panel, weekly:** 21 futures (contract jumps removed with EDGE-1's roll calendar) + gold (GLD) + BTC; ten clues of V2-SIGNALS: m1 m3 m12 w1 level change hedgers volchg dollar vix. CFTC data refetched from 1986.
- **Target:** next 5 sessions' move over own volatility, clipped at 3, its past average removed (timing only). Outcomes enter a fit only when finished (5 days + fill lag).
- **Learners:** L0 frozen ridge (fitted once: BTC to end 2018, gold and pool to end 2012); L1 the same refitted monthly on all past; L2 forgetting, half-life 3 years; L3 daily recursive least squares, .998; L4 refit per calm/stormy regime shrunk to the pooled fit; L5 small boosted trees (depth from 4 leaves, 60 rounds, random_state 0), yearly; EW = fixed-sign equal vote, no learning. Ridge penalty 300 independent observations (neighbours 100, 1000).
- **Money:** `size` = bench policy on the score standardised against its own past; `stream` = own long/short book, added at 20% of risk by add_stream, futures filled at the next close at .04%; `replace` = own holding instead of MINT's half (volatility-sized, cap .85, bench costs). Doubled costs and one day late always. "Both" = Bitcoin and gold halves together.
- **Learning entries:** `real` is MINT with the LEARNING version against best MINT; the question of the entry, learning minus its frozen or no-learning twin on the same days, is `real.over_frozen` and is quoted first in the text.
- **Lab:** each entry gets lab_clue at its own format, horizon and number of markets with its own measured link (price-only rules: lab_price). Learner entries also get the Shadow Clone table below under `lab.learner_exam`.
## Shadow Clone (one experiment for all learners)
Rivals: frozen ridge, monthly ridge, forgetting, daily RLS, regime refit, change detector, evidence gate (acts only at past t > 2), expert weights over single clues, small trees, fixed-sign vote, bandit; 8 clues of which one (or none) is real. Practice maker blocks picks penalty, half-life, rate; then frozen; exam on wild and shock with seeds 7,100,001 on: strong .15, moderate .07, weak .03, none, reversing, fading; 1 and 20 markets. Reported: points above MINT's rule, share of useless clues used (false alarm), months to halve a dead clue. Frozen controls beside them. Pokemon: specialists by market state (bull, bear, sideways / calm, stormy) = L4 and by_market of every entry.
## Primary test per code
| Code | Primary test (rule; market; window; format) | Lab |
|---|---|---|
| U-MIND | One ridge judge on the ten pool clues, trained on all 23 markets, monthly (L1); sizes both halves 2015-25; twin: equal fixed-sign vote (separate rules) | size, btc |
| S6-H8 | 100 nearest past weeks over all 23 markets on the ten clues; their mean outcome sizes both halves; forecast link on the futures 2008-25 | size |
| GOLD-MACRO | Mean of falling real yield 3 m and falling dollar 3 m; gold; size | size, gold |
| GOLD-G7 | Equal weight of the study's six signal signs (1/3/12 m trend, 50/200, real yield, dollar, crowding, calm); gold; size | size, gold |
| GOLD-LEARN | Correction "learn across markets": weights for gold learned on the 21 futures + gold, monthly (L1), against the same frozen at 2012; gold; size | size, gold |
| TM-LEARN | The engine's own rule (evidence blend, quarterly adoption on 182 unseen days, long-short) on BTC from 2017 and gold from 2005, stream; twin frozen engine | stream |
| TM-RLS | L3 on own panels of BTC and gold; stream; twin L0 | stream |
| TM-BANDIT | Hedge weights (eta 10, 90 days) over truly different arms = MINT's Bitcoin half and gold half, sum kept; twin equal halves (= MINT) | size both |
| TM-BTCFAC | Mean of calm, VIX calm, shares 3 m; BTC; size. Shown: each alone; the three on trend in the pool | size, btc |
| TM-GOLDFAC | Mean of calm (+), VIX calm (-), dollar (-), real yield (-), crowding (-); gold; size | size, gold |
| V2-D3 | CPI, jobs, Fed days since 2004 in all 23 markets: yes/no model of the next 5 days from own reaction, with and without the reactions of shares, dollar, 10-year, VIX; yearly refits; Brier gain; money: gold and BTC held in the called direction for those 5 days, stream | direction, active .15 |
| V2-LEARN | L1 against L0 on own panels, both halves, size | size |
| U3-ML | Trend-success model (logistic, 21 sessions, pool clues + age of trend) trained on trend days of all 23 markets, yearly; sizes both halves | size |
| U3-LEARN | The same model refitted quarterly against itself frozen at 2012, both halves, size | size |
| DIR-H6 | DIR-1's own score H6 with its abstention rule; BTC; direction | direction, h 1 |
| DIR-H8 | DIR-1's H8 with abstention; gold; direction | direction, gold, h 1 |
| DIR-H10 | DIR-1's H10 with abstention; gold; direction | direction, gold, h 1 |
| DIR2-T2 | H8 calls on 10- and 30-year Treasuries, yen, franc; next session; stream | stream, 4 markets |
| VV-FULL | Next-day variance: log range-HAR alone against the same + VIX level and change, own volume, dollar and share volatility, CFTC crowding, event day; yearly refits; QLIKE pooled over 23 markets; money: both halves resized by the ratio of the forecasts | size |
| HYB1-INTONLY | Monthly ridge on economic clues only (no price trend), long when forecast above 0, volatility-sized, replaces both halves | direction |
| HYB1-REGIME | L4 on the gold panel (quarterly, at least 250 rows a regime); gold; size; twin L0 | size, gold |
| BRK-MONTH | Long BTC and gold on the last day and first 3 days of a month, 10% volatility each; stream; shown: 21 futures and 421 markets from 1985 | stream, active .13 |
| S2-V1 | Version 1 is already inside MINT, so the gain is measured against the rule it replaced (plain 30-day / 50-200 account, bench costs, band .1, 5% gold funding against T-bill based), both rebuilt; no series for the combined test | lab_price |
| S2-CLUES | Six clues chosen by theory (m12 +, w1 -, level +, change -, hedgers +, dollar -), one at a time over 21 futures; a clue acts only while its past t is above 2 with the expected sign; accepted clues share the book; stream | stream, 20 markets |
| BREADTH1 | MINT's gold rule (50/200 long-flat) on the 20 futures without gold, equal risk; stream | stream, 20 markets |
| MI1-A-GOLD | Gold held only when p x win > (1-p) x loss + cost, p from U3-ML's pooled model, win and loss from past pooled trades | filter, gold |
| MI1-CAUSE-RULE | Moves above 1.5 normal days in 21 futures + gold: explained at least half by shares, yields, dollar the same day, or on a release day = informed: follow 5 sessions; the rest: fade; stream; shown: the original 470 BTC and 369 gold events | stream |
| MI1-D5 | Sign of 1, 3, 12-month return, long-short, weekly, 20 futures from 2001 (longer, rolls cleaned); stream; shown: funds | stream, 20 markets |
| MI1-D6 | Bundle at equal risk: D5, the study's gold option premium and Bitcoin option premium cycles; stream; shown: only parts positive in their own past | stream, 3 markets |
| MI1-E-DIST | Growth-best holding from premium by trend state (shrunk to Sharpe .3), forgetting volatility, past outcome shape, costs, shortfall cap; expanding from the first year; replaces both halves | lab_price |
| MI1-E-LEARN | Volatility weights over half-lives 10/20/40/80 learned from past scores (memory 126 sessions) against weights frozen at 2012; QLIKE over 23 markets; money: both halves resized | size |
| MI1-E-OTHERS | Expert mix (fixed-share weights over 30 d, 91 d, 50/200, always, cash) holds the Bitcoin half; shown: chance threshold, many-clue vote | lab_price |
| PLANNER-BTC | EIGHT-1's planner, state averages shrunk to the same state's past average in the other 22 markets (fix for "too uncertain"); replaces BTC half; shown: original | lab_price |
| PLANNER-GOLD | The same for gold | lab_price |
| ENGINE | THREE-1's eight streams and yearly skill weights, rebuilt; streams whose data cannot be rebuilt are dropped and named; stream; twin equal parts | stream |
| FULLMODEL-BTC | CONF-1's score (expected 5-day result on invested days, steps of .25 between .5 and 1.5, 0 below cost) trained on trend weeks of the pool to end 2012, frozen; BTC; tone left out (service refuses) | size, btc |
| FULLMODEL-GOLD | The same for gold | size, gold |
| DIP-HEDGE | Dips (5-day fall beyond one normal move, 5 sessions) in 8 share indexes with NO up-trend condition; stream; asked: its result in months MINT loses | stream, active .3 |
| C5-NEWS | Private headline archive Nov 2019 to Jan 2025: outlet tone, trust per outlet learned monthly from past record; BTC long and short, direction; twin: equal trust | direction |
| C5-DIPS | Dip timing learned over 421 markets since 1990 (depth, volatility jump, fear, breadth, day since low): take the better half; share funds; stream; twin plain dips | stream |
| V2-SIGNALS | The finalist "all votes" on 21 futures with positioning from 1986, clean rolls, 2004-25; stream | stream, 20 markets |
| TREES-MONTHLY | L5 on the pool clues, each view held 4 weeks, random_state 0; stream; twin all votes | stream, 20 markets |
| TRANSFER-ADAPT | L2 yearly refit on the 21 futures against L0 frozen; stream | stream, 20 markets |
| TRANSFER-BTC | L0 fitted on the 21 futures to 2012, applied to BTC; direction | direction, btc |
| SHARES-BTC | Minus the S&P 500's last 21-day move in its own volatility; BTC; direction | direction, btc |
| ALL-TOGETHER | EDGE-1 parts rebuilt with one weight each: size by hash, addresses, issuance; sizing by the U3-ML success forecast (stand-in for the big-winner model); transfer model on BTC and gold; bonds after shares on ZN and ZB (stand-in for 8 countries); .01% cheaper Bitcoin orders; 2015-25 | size |
| CLONES-FOUR | 55-day closing breakouts in the 421 markets (stand-in for the turning-point detector); trend-fact ridge fitted to end 2004, frozen; result after 10 sessions, 2005-25; money: breakouts with score above 0 in funds, futures, currencies; stream | stream |
| Q7-EXPERTS | Fixed-share weights over 12 speeds (5 to 500 days, rate and share as registered) on 23 markets, long-flat; stream; twin equal vote | stream, 20 markets |
## Amendments
All made while the code was being written or after a first look; each says which.
1. **Replacement tests** (HYB1-INTONLY, MI1-E-DIST, MI1-E-OTHERS, PLANNER-*): a rebuilt holding times the daily price move does not equal MINT's own half (financing, idle interest, order timing). The whole half is therefore replaced, with 3% a year financing on Bitcoin, and MINT's plain trend rule rebuilt in the same machinery is the twin (`over_frozen`). Made after seeing that the first version favoured MINT.
2. **VV-FULL** uses 22 markets (NQ has no daily range in the free files; ES uses the S&P 500 index range).
3. **U3-ML, U3-LEARN, MI1-A-GOLD, FULLMODEL**: the pooled trend state is 50/200 for every market and 21 sessions for Bitcoin.
4. **S2-V1**: also shown with the same financing assumption on both sides, which is the fair comparison.
5. **TM-RLS** money from June 2019 and **V2-LEARN** from January 2019: the first dates on which both frozen twins exist.
6. **MI1-A-GOLD** and other pooled models leave the traded market's own history in the training (always past only).
7. **DIR2-T2**: orders fill at the next close as in the original study, so the "next day" is the first session after a realistic fill; faster fills are shown.
8. **MI1-D6**: premium results are booked on the day each cycle ends; doubled cost = one more volatility point (gold) and .3% (Bitcoin) a cycle.
9. **S2-CLUES**: no clue ever passed the gate, so the money effect is exactly 0; the ungated six clues are the twin.
10. **ENGINE**: all eight streams could be rebuilt with the original code (coin prices, funding and 22 funds downloaded again); doubled cost was not rerun because costs sit inside the old stream code.
11. **C5-DIPS**: the model learns from share-like markets only (shares, share indexes, share funds), not from currencies and commodities. **CLONES-FOUR**: 8 facts, fill at the next close (not the open).
12. **C5-NEWS**: 38 outlets with at least 300 Bitcoin headlines; the word list is the one of CONF-1.
13. **After the first look, secondary**: TM-LEARN against a frozen twin with the same average tilt; CLONES-FOUR inside up- and down-breakouts; PLANNER-GOLD against always-in-the-market.
14. **Shadow Clone**: 12 markets stand for 20 (as in bench.py), the first 1,000 days of each world are for learning only, trees refit yearly.
