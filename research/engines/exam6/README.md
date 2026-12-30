# EXAM-6: sealed hidden bank for ENGINES-1
SEALED: developers must not open this folder before their forms are frozen. Paper only. No data from 1 July 2025 or later.

`from exam6 import WORLDS, make`; `make(world, h)` gives a World as in BRIEF.md. The same (world, h) always gives the same bytes. Any h >= 0. About 2 ms a world, largest seen 8 ms (first call after an edit also compiles). 56 families: 24 hard + 6 ordinary for Bitcoin, 20 hard + 6 ordinary for gold.
Files: exam6.py, bank.npz (standardised real moves; needed), build_bank.py (made the bank), check.py (realism), ac.py (short-memory check). Suggested seeds for the exam: h = 0..199. Seeds 0..199 and 1000..1039 were seen by the examiner for realism only.

sha256 exam6.py  cfe7a2240fa8e7940adc84214a852c902a95d773b5c0527c4d3a574647ed0cee
sha256 bank.npz  a21af83afc76e8a2fd226d074c2a57c95511d130fd7275a398c745d60d86d8d7

## Bitcoin
b_01 strong rises with setbacks | b_02 slow rise | b_03 long fall (280-1000 days, -55 to -91%) | b_04 gradual decline | b_05 sideways round a drifting centre | b_06 false breakouts, each larger and longer; the last is sometimes real | b_07 sudden crashes | b_08 falls with V or W recovery | b_09 crash-recovery cycles | b_10 calm, then a shock never seen before (mostly down) | b_11 wild | b_12 no trend for years | b_13 quickly changing regimes | b_14 several irregular waves at once | b_15 decline with violent rallies | b_16 steady rise, then an instant crash | b_17 trends whose swing changes fast | b_18 negative and switching funding | b_19 cost jumps and thin markets | b_20 failure of the exchange | b_21 crowd market with forced closing | b_22 outages and delays, mostly in shocks | b_23 three to five bad things at once | b_24 strong rise with sharp crashes, mostly won back
Ordinary: b_o1 long real blocks (250-900 days) | b_o2 middle (50-250) | b_o3 short (10-50) | b_o4 real moves and real swing paths drawn apart | b_o5 model only | b_o6 blocks of other real markets at Bitcoin's swing
## Gold
g_01 strong rise | g_02 driven by rate cycles and a slow dollar (T-bill rate follows the same cycle) | g_03 long bear as 2011-15 | g_04 slow decline of a generation as 1980-2000 | g_05 sideways | g_06 false breakouts | g_07 dash for cash, often won back | g_08 V and W | g_09 crash-recovery cycles | g_10 calm, then a shock never seen before | g_11 wild | g_12 no trend for years | g_13 quickly changing regimes | g_14 irregular waves | g_15 decline with violent rallies | g_16 steady rise, then an instant crash | g_17 trends whose swing changes fast | g_18 thin and dear market, or outages in shocks | g_19 crowd market with forced closing | g_20 several bad things at once (sometimes a broker loss of 2-30%)
Ordinary: g_o1 .. g_o6 as for Bitcoin (blocks are the same number of sessions).

## Mechanisms
Noise, drawn by chance per world in most hard families: (1) real standardised moves of the same asset in blocks, with their lows and swings; (2) the same from 87 other markets; (3) own model: five time scales of swing from days to over a year, fat-tailed shocks, own moves raise later swings; (4) crowd model: followers at two speeds, a pull to value, borrowed longs and shorts forced out at a margin. Block joins go to a day with a similar swing and similar last month, so clustering and momentum survive.
Trends: (a) stretches with log-scale lengths, made of uneven bursts, stalls and counter-moves; (b) rate and dollar cycles (g_02); (c) crowding (b_21, g_19 and noise 4); (d) sums of waves whose period and size wander; (e) false breakouts by a moving centre of attraction; (f) whatever trend real blocks carry. Fast drift always raises the swing, so no stretch is a clean line.
T-bills: real windows of the 13-week rate since 1985 less .25. Funding: follows the last weeks' rise plus noise; middle about 11%, 5% points about -10 and +35.
Ordinary families keep 35-65% of the real drift (real log drift .63 a year Bitcoin, .10 gold); costs normal, no outage, no failure.

## Realism
Medians; real = overlapping 3-year windows with the same warm-up; ordinary = 200 worlds each. Swings: worst day over the swing known the day before. Trend = share of days with a 30-day move above one swing. Return and fall in %.
| | swing/yr | kurtosis | worst day | clustering 1d / 20d | trend | E1 return / fall | hold return / fall |
|---|---|---|---|---|---|---|---|
| Bitcoin real | 75 | 10.6 | -9.5 | .14 / .07 | .37 | 34.8 / 17.2 | 29.4 / 56.2 |
| b_o1 | 67 | 4.8 | -5.6 | .15 / .08 | .35 | 26.3 / 18.5 | 26.0 / 49.0 |
| b_o2 | 63 | 4.6 | -5.9 | .18 / .07 | .34 | 28.1 / 18.5 | 29.2 / 47.4 |
| b_o3 | 62 | 5.0 | -6.0 | .17 / .06 | .36 | 23.1 / 17.9 | 24.4 / 48.6 |
| b_o4 | 73 | 10.8 | -7.5 | .21 / .06 | .35 | 32.8 / 17.2 | 35.2 / 47.1 |
| b_o5 | 64 | 5.0 | -5.2 | .16 / .08 | .39 | 14.2 / 19.1 | 24.1 / 51.5 |
| b_o6 | 61 | 2.9 | -4.7 | .16 / .07 | .30 | 8.1 / 19.3 | 26.6 / 43.6 |
| gold real | 17 | 3.2 | -4.8 | .02 / .09 | .32 | 6.8 / 12.7 | 8.7 / 13.3 |
| g_o1 | 16 | 3.1 | -4.4 | .02 / .08 | .31 | 3.8 / 11.7 | 6.1 / 15.0 |
| g_o2 | 16 | 3.4 | -4.6 | .01 / .07 | .32 | 3.0 / 11.8 | 4.8 / 15.6 |
| g_o3 | 16 | 2.8 | -4.6 | .01 / .05 | .31 | 4.0 / 11.1 | 5.7 / 14.1 |
| g_o4 | 17 | 4.5 | -5.1 | .05 / .08 | .31 | 4.4 / 10.9 | 6.2 / 15.1 |
| g_o5 | 16 | 8.4 | -6.0 | .14 / .06 | .33 | 3.4 / 11.2 | 3.7 / 17.1 |
| g_o6 | 15 | 3.1 | -4.7 | .09 / .07 | .32 | 2.5 / 11.5 | 4.3 / 14.6 |

E1's return over the whole real past (this spec.py): Bitcoin 48.1 with a fall of 18.6; gold 7.1 / 22.3 (futures) and 7.6 / 21.1 (GLD). Bitcoin ordinary families average about 22, gold about 3.5: near half, as planned. E1 falls match.
Only cash, E1 and hold were run here. No other specialist was run.

## Known weaknesses
- The Bitcoin real windows are few and overlap: March 2020 (16 swings in a day) sits in several of them, so the ordinary families' typical worst day is milder than real. The largest event can still be drawn.
- Real Bitcoin and gold moves are inside mechanisms 1, so a form fitted to real history is not fully blind there. b_o5, b_o6, g_o5, g_o6 and the model worlds are the cleaner test. b_o5 and b_o6 are poorer for trend rules than real Bitcoin was.
- The developers also use real blocks and a swing-and-tail model; the code is separate and was not compared, but the ideas overlap.
- b_09, b_14, b_15, b_21, g_09, g_14, g_15, g_19 have more day-to-day carry-over (daily .07-.12, five days up to .20) than real history (about 0 and .07), which favours very fast trend rules a little. Look at results without them.
- b_12, g_12, b_06, g_06 are made to turn back and favour fading rules by design.
- Settings were adjusted for realism after looking at swing, tails, carry-over, E1 and hold.
- Gold outages, exchange failures and Bitcoin funding extremes have no long history; their size and frequency are judgement.
- Weekends are a fixed fifth session in the model noise (no holiday calendar); funding is given once a day.
- Families are equally weighted, not by how often such markets occur.
