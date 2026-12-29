# Trend and risk methods of professional firms (literature team, 29 December 2026)
Paper research. No market price was read or scored. Formulas are in `candidates.py`, run only on made-up walks.

**How each source was read.** FULL = text or code opened here. EXTRACT = only a search summary or abstract; the site was blocked (Man, Duke, SSRN, AQR, CME, core.ac.uk, Alpha Architect, Carver's blog). An extract can be wrong in detail. For sources marked EXTRACT that I did not try to open myself, this is said.
**Not opened on purpose:** papers dated 1 July 2025 or later (arXiv 2507.15876, 2510.23150, 2607.01550, 2607.19497; Graham's primer of May 2026), because of the rule on dates. A search summary did show me a sentence or two on trend results after that date (one says fast trend has weakened since 2008). It is not used below.

## Short answer
- E1 already holds most of what these firms publish: size by swing, a 20-day half-life, several trend lengths, flat strength above one swing, a cap and a no-trade zone.
- Three published ideas are really missing: dividing each day's move by that day's own swing, holding on in a correction, and a crossover signal with three speeds.
- No source promises a gain for one coin and one gold market. Their results mostly come from about 25 to 70 markets. Expect changes under 2 points a year, which the past cannot prove.

## Cards
Fields: **Source** / **Problem and why it works** / **Formula** / **Needs** / **Small account?** / **Tried in MINT?** / **Use for E1**

### 1. Crossover signal and response function (Man AHL)
- **Source:** Baz, Granger, Harvey, Le Roux, Rattray 2015, "Dissecting Investment Strategies", SSRN 2695101. Original: EXTRACT, abstract only. Formula: FULL, but second-hand, from Lim, Zohren, Roberts (https://arxiv.org/pdf/1904.04912) and the Oxford team's code (https://raw.githubusercontent.com/kieranjwood/trading-momentum-transformer/master/mom_trans/classical_strategies.py).
- **Problem and why:** one lookback depends on one old price. Averages weigh all past moves smoothly. The response function cuts size in very stretched trends, where reversals are feared.
- **Formula:** m(n) = exponential average with half-life log(.5)/log(1-1/n). q = [m(S)-m(L)] / std of price over 63 days. Y = q / std of q over 252 days. Speeds (S,L) = (8,24), (16,48), (32,96), equal weight. Size = Y exp(-Y^2/4)/.89, highest at Y = sqrt(2). (The PDF's text reads "0.894", probably .89 and a footnote mark; the code has .89.)
- **Needs:** daily closes, 315 days of warm-up. **Small account:** yes.
- **Tried:** no crossover signal for Bitcoin found on disk. The fall in size was not tried, but refine/falls tested the warning "price 40% above its average": the next 20 days still beat T-bills.
- **Use:** changes 3 and 6.

### 2. Volatility targeting (Man AHL)
- **Source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison, Van Hemert 2018, "The Impact of Volatility Targeting" (https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf). EXTRACT.
- **Problem and why:** wild periods last, so size can be cut in them. Sharpe rises only for shares and credit (US shares .40 to .48-.51), where falls and swings come together. For bonds, currencies and commodities the gain is negligible. Extreme days shrink everywhere.
- **Formula:** size = target / swing; a 20-day half-life is reported by Quantpedia, target 10%.
- **Small account:** yes. **Tried:** in E1; hourly swing (I1), larger of 20 and 365 days (B1), larger of 20 and 5 days (C1) tried.
- **Use:** none new. It warns that gold should gain little from it.

### 3. Defences in crises and trend speed (Man)
- **Source:** Harvey and others 2019, "The Best of Strategies for the Worst of Times" (https://people.duke.edu/~charvey/Research/Published_Papers/P140_The_best_of.pdf); "The Need for Speed in Trend-Following Strategies", January 2023 (https://www.man.com/insights/need-for-speed-trend-following). EXTRACT, neither opened (hosts blocked).
- **Findings:** eight share falls over 15% and three recessions, 1985-2018. Puts protect but cost much. Gold is called an unreliable hedge. Trend and quality shares held best. Speeds of 4 to 24 weeks on 50 markets, 1995-2022: slower has the better Sharpe before crisis, faster has better crisis profit and more positive skew.
- **Tried:** E1's 20-40 days is 3 to 6 weeks on a seven-day market, so at Man's fast end. Moving weights between speeds is closed.
- **Use:** supports including a slower speed (change 3), fixed weights only.

### 4. Turning points (Goulding, Harvey, Mazzoleni)
- **Source:** "Momentum Turning Points", JFE 2023 (https://scholars.duke.edu/publication/1586630); "Breaking Bad Trends", FAJ 2024 (https://people.duke.edu/~charvey/Research/Published_Papers/P167_Breaking_bad_trends.pdf). EXTRACT; definitions also in Wood and others (FULL, card 11).
- **Problem and why:** slow signals are late, fast ones give false alarms. When they disagree, the kind of disagreement tells something.
- **Formula:** slow = sign of 12-month return, fast = sign of 1-month return, w = (1-a) slow + a fast. Bull +/+, Correction slow+/fast-, Bear -/-, Rebound slow-/fast+. Reported direction: slower after Correction, faster after Rebound. The estimated weights were not visible.
- **Small account:** yes. **Tried:** half of it. E1 does the opposite in both states: out in a Correction, often half size in a Rebound. The Rebound side is N2, H4 and T1 (inconclusive or refused). The Correction side was not found in the ledgers.
- **Use:** change 2.

### 5. Drawdown rules (Man; CFM)
- **Source:** Van Hemert, Ganz, Harvey, Rattray, Sanchez Martin, Yawitch 2020, "Drawdowns", JPM 46(8) (https://www.man.com/insights/youre-fired). EXTRACT. Rej, Seager, Bouchaud 2017, "You are in a drawdown. When should you start worrying?" (https://arxiv.org/pdf/1707.01457). FULL. I found no separate paper named "Drawdown-based stops".
- **Problem and why:** the worst fall depends on time, Sharpe and how long risk stays high. A drawdown rule is useful if the skill can die; it wrongly sacks good managers too. That is a rule for replacement, not proof that cutting size pays.
- **Formula (CFM, ten years, 5% line):** depth = 1.50 x yearly swing / Sharpe; length = 2.14 / Sharpe^2 years.
- **Small account:** yes. **Tried:** stepwise brake, later release, account brake, yearly floor, brake memory: closed or inconclusive. A brake set per market in units of its swing was not found.
- **Use:** change 8. Also a watch line for a paper test (below); it changes no return.

### 6. Optimal drawdown control (Grossman and Zhou)
- **Source:** Grossman, Zhou 1993 (https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html). EXTRACT. Theory: Cherny, Obloj (https://arxiv.org/pdf/1110.6289). FULL, parts read.
- **Formula:** wealth W never under aM (M = peak). Position in dollars = (W - aM) x mu / (sigma^2 x [a + r(1-a)]), r = risk aversion. The bracket is stated by Cherny and Obloj; the last step is my own algebra from their Example 3.3.
- **Limits:** needs trading without gaps. Later work (Klass, Nowicki 2005, extract) shows it is not always optimal in steps.
- **Tried:** yes. round4/partials (floor 10%, 5.5 x cushion) and D1: better shape against rare falls, no skill. **Use:** none; closed.

### 7. Time series momentum (AQR)
- **Source:** Moskowitz, Ooi, Pedersen 2012, formula FULL but second-hand in arXiv 1904.04912; Hurst, Ooi, Pedersen, "A Century of Evidence" (https://www.aqr.com/insights/research/journal-article/a-century-of-evidence-on-trend-following-investing), EXTRACT; the file link returned a web page, not the paper.
- **Formula:** size = sign(12-month return) x 40% / yearly swing. The century study takes the equal mean of 1, 3 and 12 months over 67 markets; reported good in 8 of 10 largest falls of a 60/40 fund.
- **Tried:** E1's Bitcoin book is this with shorter lengths and the same 40%. **Use:** none beyond change 3.

### 8. Why trend had poor years; craftsmanship (AQR)
- **Source:** Babu and others, "You Can't Always Trend When You Want", EXTRACT through a reader's thread (https://threadreaderapp.com/thread/1215121710736793600.html). Levine, Pedersen 2016, "Which Trend Is Your Friend?" (https://www.aqr.com/insights/research/journal-article/which-trend-is-your-friend), EXTRACT. AQR papers named "Trend following and drawdowns" or "craftsmanship" were not found; Man has an article called "Is This Time Different?" (June 2025, extract).
- **Findings:** trend pays in proportion to the size of moves; the poor 2010s had small moves, not worse trend skill. Moving averages and past returns are in general the same filter, so execution, sizing and spread matter more than the filter.
- **Use:** a warning. Change 3 should then add little by itself.

### 9. Two centuries of trend (CFM)
- **Source:** Lemperiere and others 2014 (https://arxiv.org/pdf/1404.3274). FULL.
- **Formula:** s = (price - exponential average of 5 months) / average absolute monthly move. Next move = a + b s* tanh(s/s*), s* = .89, b = .075. A drawdown typically lasts 1/Sharpe^2 years. Sharpe about .8 for 2 to 10 months, .57 at 20.
- **Why it matters:** strength stops helping above about one unit, but the authors call a true reversal at large strength "suspicious".
- **Tried:** E1's strength is flat above one swing, nearly the same shape. **Use:** none; it argues against change 6.

### 10. Convexity of trend (CFM)
- **Source:** Dao and others 2016 (https://arxiv.org/pdf/1607.02410). FULL, sections 1 to 2.
- **Formula:** profit over T days = (k/2) [(sum of moves)^2 - sum of squared moves]. With moves R = D / swing of the day before, expected profit = (k T/2)(Z^2 - 1), Z = sum R / sqrt(T). Position = k t EMA(R) / swing; swing from a 10-day average x 1.05. A sign rule gives |Z| - sqrt(2/pi).
- **Meaning:** the book wins when the total move beats the daily noise. It gives no protection against gaps shorter than its own length.
- **Tried:** E1 uses the raw move divided by today's swing, not each day's move by its own swing. Not found in the ledgers. **Use:** change 1.

### 11. Slow momentum with fast reversion (Oxford-Man)
- **Source:** Wood, Roberts, Zohren 2021 (https://arxiv.org/pdf/2105.13727). FULL.
- **Formula:** change score n = 1 - 1/(1+exp(-(L_change - L_plain))), from two Gaussian-process fits over 10 to 252 days, fed with past returns and crossovers into a neural network trained on Sharpe.
- **Needs:** about 50 futures and long training. **Small account:** not honestly; two markets cannot train it.
- **Tried:** learners are closed. **Use:** none.

### 12. Practical risk engineering (Robert Carver, ex Man AHL)
- **Source:** his code pysystemtrade: https://raw.githubusercontent.com/robcarver17/pysystemtrade/develop/sysdata/config/defaults.yaml, sysquant/estimators/vol.py, systems/buffering.py, systems/risk_overlay.py, systems/provided/attenuate_vol/vol_attenuation_forecast_scale_cap.py. FULL. His blog: blocked.
- **Constants:** forecast average 10, cap 20. Swing = .7 x 35-day-span average + .3 x its 10-year average. Another version keeps the swing at or above its own 5% point of 500 days. Buffer = 10% of the average position, trade only to its edge. Multiplier for spread at most 2.5, smoothed over 125 days. Attenuation = 2 - 1.5 x rank of today's swing against its 10-year mean, smoothed over 10 days. The overlay takes the smallest of four risk limits.
- **Small account:** all but the multiplier (two markets at 50/50 without borrowing leave it no room). **Tried:** no-flicker zone and partial trading closed; blend close to B1. The low-point floor and attenuation were not found.
- **Use:** changes 5 and 7.

### 13. Best rule by theory (Zakamulin, Giner; Grebenkov, Serror)
- **Source:** "Optimal trend-following rules in two-state regime-switching models" 2024 (https://alphaarchitect.com/optimal-trend-following-rules-in-two-state-regime-switching-models/), EXTRACT. Grebenkov, Serror 2013 (https://arxiv.org/pdf/1308.5658), FULL, parts read.
- **Findings:** if bull and bear markets end at random, an exponential average is best. If they are likelier to end as they age, the best rule looks like a crossover (MACD). Without costs the best decay = l sqrt(1 + 2 b^2/l), l and b being the market's own trend decay and strength; costs make it slower.
- **Use:** supports change 3. The market's own l and b cannot be measured well on one coin.

### 14. Spread over linked trends (Grebenkov, Serror)
- **Source:** "Optimal Allocation of Trend Following Strategies" (https://arxiv.org/pdf/1410.8409), FULL, parts read. **Rule:** lower market i by its link with j times j's signal. **Tried:** shared limit and link-aware split (refine/alloc) closed or unprovable; the link is .07. **Use:** none.

## Institutions: documented facts only
| Firm | What it published | Read |
|---|---|---|
| Man AHL / Man | Cards 1 to 5; 20-day half-life; speeds of 4 to 24 weeks | Extract, formulas second-hand |
| AQR | Cards 7, 8; 67 markets, 1/3/12 months | Extract |
| CFM | Cards 5, 9, 10 | Full |
| Oxford-Man Institute | Card 11 and arXiv 1904.04912 | Full |
| Winton | Duke, Harding, Land 2013, "Historical Performance of Trend Following": trend forecasts work, but the fastest systems (about 1 week) lost skill steadily; 6 and 13 weeks compared; equal risk by sector (https://www.trendfollowing.com/whitepaper/d.pdf) | Extract, not opened |
| Aspect Capital | "Trend Following: How?", January 2023: medium term, 3 months or more, is most common (https://aspectcapital.s3.amazonaws.com/documents/Aspect_Capital_Insight__Series_-_Trend_Following_-_How.pdf) | Extract, not opened |
| Systematica | Nothing concrete found in one shared search | None |
| Campbell & Company | Nothing concrete found in one shared search | None |
| Transtrend | No caps by asset class; tracks "trend risk" shared by markets since 2015 (https://www.risk.net/awards/7926401/quant-investment-house-of-the-year-transtrend); 2016 paper: links rise in extremes | Extract, not opened |
| Graham Capital | July 2022: leaving or joining trend after falls gives no steady gain; test model = 200-day average, 30-day swing, 15% target (https://www.grahamcapital.com/wp-content/uploads/2023/08/Is-Trend-Following-Performance-Mercurial_July-2022-1.pdf) | Extract, not opened |
| Bridgewater | "The All Weather Story": balance risk over growth and inflation surprises (https://www.bridgewater.com/research-and-insights/the-all-weather-story). No stress-test numbers found | Extract, not opened |
| Two Sigma | Venn's trend factor: each market's own past returns, futures and forwards, four classes (https://venn.twosigma.com/vennsights/momentum-and-trend-following); lookbacks not found | Extract, not opened |
| Renaissance, D. E. Shaw, Citadel, Jane Street | Nothing on trend or risk rules found. Renaissance was not searched by itself; the others shared one search | None |

## Ranked list: eight changes to E1 not found in MINT's ledgers
p = daily closes of one start hour; r = daily move; v = E1's swing; y = E1's strength before its clip = (p_t/p_{t-L}-1)/(v sqrt(L)); f = (1+clip(y,0,1))/2 when y > 0, else 0. Everything else in E1 stays. One change at a time.

| # | Change | Formula | For | Against |
|---|---|---|---|---|
| 1 | Each day's move by its own swing | y = sum over the last L days of r_i/v_{i-1}, divided by sqrt(L); in when y > 0 | CFM, full text; no new constant; one shock day no longer rules the signal | Often the same sign as now, so a small effect |
| 2 | Hold half in a Correction | if y <= 0 and p_t > p_{t-365}: f = .5 instead of 0; brake and 200-day rule unchanged | Goulding and others; not found on disk | Close to a slower exit, and 25 exits failed; size .5 is my choice; exposure rises, so equal swing and equal fall decide |
| 3 | Three-speed crossover | 3 books per hour, y = Y(S,L) of card 1 for (8,24), (16,48), (32,96); in when Y > 0; replaces the five lengths | Man, Zakamulin | AQR: filters are nearly the same; needs 315 days |
| 4 | Gentler start for gold | y = (MA50/MA200 - 1)/(v sqrt(37.5)); gold size x (1+clip(y,0,1))/2 | E1's Bitcoin rule carried over; 37.5 is exact for a random walk, not fitted | Mostly less exposure; my extension, not a firm's rule |
| 5 | Floor under the swing | size with max(v, 5% point of v over the last 500 readings) | Carver; aims at the calm-then-crash weakness | Relative of B1, which lost; acts rarely |
| 6 | Smaller size in stretched trends | if y > sqrt(2): f = (1+g(y)/g(sqrt 2))/2, g(y) = y exp(-y^2/4) | Man's published curve | CFM doubts it; MINT's own warning test says selling did not pay |
| 7 | Attenuation by swing rank | size x EMA(span 10) of (2-1.5q)/1.25; q = rank among all past readings of v / its mean over up to 2,500 days | Carver | Cuts twice for one cause; near the refused storm cut; may exceed 1, so the cap stays |
| 8 | Brake in units of swing | line = .375 x yearly target: Bitcoin 15% (as now), gold 4.5% (now 15%) | Fall depth grows with swing / Sharpe (CFM) | The brake already costs return; gold would brake far more often |

**Checked on 60 made-up walks of 4,000 days** (errors in brackets): all formulas ran and used no later data. Spread of y: E1 .97 (.01), change 1 1.03 (.01), gold 1.07 (.02). **The crossover does not have a spread of one:** 1.17 (.01), 1.52 (.03), 1.75 (.03) for the three speeds, so it reaches full size sooner. Mean f: E1 .400 (.005), change 2 .497 (.007), change 6 .393 (.004). Change 5 raised the swing by 1.0% on average.

**Tests that decide:** a smaller or larger E1 at equal swing and at equal worst fall. Changes 4 to 8 mostly move exposure, so they need this most. "Not found" rests on a word search and the ledgers named in the brief, not on reading every file.

**Watch line, not a change:** for a paper test with swing s and assumed Sharpe S, worry when the fall passes 1.5 s/S or lasts over 2.14/S^2 years. The constants are for a ten-year record.
