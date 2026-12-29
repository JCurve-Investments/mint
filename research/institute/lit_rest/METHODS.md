# Execution, capital use, prediction, adaptive learning: what firms publish and what MINT can still test
29 December 2026. Literature only: no price was read, nothing was scored. Paper research.

**Answer.** Most of what these firms publish on these topics is already in MINT or was tried there. No published method here promises a clear gain in return. Seven changes are left. Two act on parts of the form; the other five make its figures and alarms more honest.

**How much was read.** F = full text downloaded, the sections used were read. S = only a search extract or the search tool's summary. M = formula from memory, not seen in a source: check before coding. The network blocked twosigma.com, deshaw.com, senate.gov, duke.edu, wu.ac.at, davidhbailey.com, ucsd.edu, conference.nber.org, wikipedia.org; nber.org answered 403. So every company page below is S. Only arXiv papers are F.

## 1. Cards

### Trading and cost
**C1 No-trade zone** (Davis-Norman 1990, Leland 1999, Martin 2014, CFM 2012, Muhle-Karbe and others 2017)
- Read: Martin https://arxiv.org/pdf/1603.06558 (F); CFM https://arxiv.org/pdf/1203.5957 (F); primer https://arxiv.org/pdf/1612.01302 (F); Leland https://escholarship.org/content/qt0fw6k0hm/qt0fw6k0hm.pdf (S, with Davis-Norman described in it).
- Problem: small trades eat the profit. Why it works: loss from being slightly off target grows with the square of the gap, cost only in line with it.
- Formula: half-width d = (3/2 x e x G x s_w^2 / s_X^2)^(1/3). e cost per unit traded, G wished money swing per unit of Sharpe, s_w daily swing of the target, s_X daily swing of the asset. Outside the zone trade only to its **edge**. CFM's yes/no version: act when the forecast passes q = (3/2 x cost x b^2)^(1/3), b the forecast's daily change. Leland: almost 50% less turnover than fixed-date resets.
- For E1 (own arithmetic, G .4, s_w/s_X from .5 to 1.5): .04 to .08 at .05% cost, .05 to .10 at .08%.
- Needs: own cost and daily target. Small account: yes.
- MINT: tried. refine/cost found .05 in theory against .20 used, and no width could be told apart (.05: +.21 (.53); .10: +.71 (.48)). A width scaled to size, zones of 2 and 5 points, partial trading and a no-flicker zone were also tried. **Closed.**

**C2 Trade part of the way to an aim** (Garleanu-Pedersen 2013; AQR's Pedersen)
- Read: abstracts through https://www.nber.org/papers/w15205 (S). Formula M.
- Problem: several signals that fade at different speeds. Why: a slow signal still pays after the cost is spent.
- Formula (M): x_t = (1 - a/L) x_(t-1) + (a/L) aim_t; aim = (gS)^-1 B [f_k / (1 + p_k a/g)], p_k the fading speed of signal k, L cost, g risk aversion. Assumes cost grows with the square of the trade.
- MINT: partial trading closed. Fixed weights that favour slow lengths are untried, but with p = 1/length and a/g = 10 days (assumed) the five weights are .18, .19, .20, .21, .22. **Too close to equal to matter.**

**C3 Square-root impact** (CFM: Toth and others 2011; Donier and Bonart 2015 on Bitcoin)
- Read: https://arxiv.org/pdf/1105.1694 (F), https://arxiv.org/pdf/1412.4503 (F).
- Formula: price move = Y x s x sqrt(Q/V). Y = .9 (spread .35) on Bitcoin, over a million parent orders; exponent about .5. About a third fades afterwards, by equilibrium theory cited there.
- For MINT: with s 3% and V $20 billion a day (both assumed) $25,000 moves the price .003%, $1 million .02%.
- MINT: own impact worked out in round4/partials (.03 a year at $100,000). **Nothing to gain.**

**C4 Optimal slicing** (Almgren-Chriss 2000) and **implementation shortfall** (Perold 1988)
- Read: formula in search extracts, e.g. https://arxiv.org/pdf/1403.2229 (S). Perold: definition M.
- Formula: left to trade x_k = X sinh(k(T - t_k)) / sinh(kT), k about sqrt(l s^2 / h); l dislike of risk, h temporary impact. Shortfall = paper result less real result = delay + spread and impact + fees + missed trades (M).
- Why: slicing trades impact against price risk. MINT's impact is near zero, so the formula says trade at once.
- MINT: tried. Slices over 15 to 60 minutes gained +.04 to +.16 (.06 to .16). **Closed.**

**C5 Real trading costs of a large manager** (AQR: Frazzini, Israel, Moskowitz)
- Read: https://www.aqr.com/Insights/Research/Working-Paper/Trading-Costs (S).
- Fact: $1.7 trillion of live orders, 21 stock markets, 19 years; costs about ten times smaller than earlier studies said. Basis points and coefficients not seen.
- MINT: same direction: books measured .000 to .011% against .08% charged. **Keep the caution.**

**C6 Learning which execution program to use** (Man AHL)
- Read: reprint, https://www.gsfm.com.au/2018/04/16/ai-coming-to-a-portfolio-near-you/ (S). Fact: slippage about 10% lower. Method not stated in the extract.
- Needs thousands of orders; MINT has roughly a hundred a year and tiny slippage. **No.**

### Capital use
**C7 Security for contracts: T-bills and futures** (managed futures funds, portable alpha)
- Read: Russell https://russellinvestments.com/us/blog/portable-alpha (S); AlphaSimplex fund filing https://sec.gov/Archives/edgar/data/52136/000175272421119273/0001752724-21-119273.txt (S).
- Facts: first margin 5 to 7% of a stock-index future, 2 to 4% for bonds; cash buffer 10 to 15% and 5 to 10%; margin may be posted in T-bills. The fund held 91.9% in short-term paper, 54.6% in Treasuries (31 March 2021).
- Formula: return = contract return + T-bill rate x (1 - idle share).
- MINT: coins as security, T-bill fund and gold futures are done or worked out (+.25, +.02, +.04). Left: crash dollars, which give up .26 to .4 a year. **See test 3.**

**C8 Loss limits by step** (Millennium; press only)
- Read: https://www.hedgeweek.com/millennium-axes-star-trader-after-less-than-year/ (S), https://www.aol.com/strategy-69-billion-hedge-fund-193733084.html (S). Facts: capital halved at -5%, usually dismissed at -7.5%, with exceptions. No reliable figures for Citadel or Point72.
- Why it works there: hundreds of teams; money moves to another one. MINT has two books and nowhere better to move it.
- MINT: stepwise brake, floors, account brake tried. **Closed.**

**C9 Size by distance from the high** (Grossman-Zhou 1993)
- Read: https://arxiv.org/pdf/1110.6289 and https://arxiv.org/html/1206.2305 (S). Formula (M): risky money = m x (wealth - a x high), m the free growth-best share.
- MINT: "room rule" lost 1.69 (.77), floors lost. **Closed.**

**C10 Leverage is not risk; path and financing matter** (D. E. Shaw 2009-10)
- Read: https://www.deshaw.com/assets/articles/DESCO_Market_Insights_vol_2_no_1_20100302.pdf and https://www.deshaw.com/assets/articles/DESCO_Market_Insights_vol_1_no_2_20090706.pdf (S). No constants seen.
- MINT: squeeze, failed exchange and refill are modelled. **Nothing new.**

### Forecasts
**C11 Size by swing** (Man AHL: Harvey and others 2018)
- Read: https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf (S, abstract and extracts; also https://alphaarchitect.com/volatility-targeting-improves-risk-adjusted-returns/).
- Facts: Sharpe gain only in risk assets (stocks .40 to about .48 to .51) and "negligible" in bonds, currencies, commodities; the worst losses shrink everywhere. Half-life 20 days.
- Formula: size = target / swing. MINT: in use, 20 days. For gold expect smaller losses, not more return.

**C12 Range of 1, 5, 22 days, jumps apart, rough volatility** (Corsi; Hu, Kuo, Hardle; Gatheral, Jaisson, Rosenbaum)
- Read: Bitcoin https://arxiv.org/pdf/1912.05228 (F); https://arxiv.org/pdf/1410.3394 (F); rival view https://arxiv.org/pdf/2010.07402 (F, abstract).
- Formulas: log RV(t+h) = c0 + c1 log RV_day + c5 log RV_week + c22 log RV_month, with jump J = RV - TBPV as further terms. TBPV is two-step variation where a move above 3 local swings is replaced. Rough: weight of a past day at age u is proportional to 1/((u + h) u^(H + 1/2)), H about .1.
- Facts, Bitcoin, 30 days ahead: loss (QLIKE) .730 without jumps, .690 with jumps, .626 with signed jumps; no gain at 1 day. Large *positive* jumps lower the next swing.
- MINT: the plain range forecast was tried (resurrect/news_vol): risk nearer to target (monthly miss .29 to .17) and -3.1 (2.7) a year at equal risk. The jump split was not tried. **Test 5, low hope.**

**C13 Tail forecast: filtered history + extreme value curve** (McNeil-Frey 2000)
- Read: abstract, https://econpapers.repec.org/RePEc:eee:empfin:v:7:y:2000:i:3-4:p:271-300 (S). Formulas M; the search tool gave the same.
- Steps: z = (r - m)/s with s known the day before. Fit the curve to losses of z above u: z_q = u + (b/x)[((n/k)(1 - q))^-x - 1]; limit = m + s z_q; mean loss beyond = m + s[z_q/(1 - x) + (b - x u)/(1 - x)], for x < 1. For many days: draw the z again and update s each step.
- Why: s follows the calm and the storm, the curve handles what is rarer than the record.
- MINT: one-day limits from the own past shape work (17 breaks at 18.5 expected; normal curve 31). The fitted curve and paths over many days were not found. **Tests 3 and 4.**

**C14 Regimes by a mixture of normal curves** (Two Sigma 2021)
- Read: https://www.twosigma.com/articles/a-machine-learning-approach-to-regime-modeling (S). Data: their factor lens. Number of regimes and constants not seen.
- Formula (M): p(x) = sum of w_k N(x; m_k, S_k). It names the present state; the extract claims no profit from timing.
- MINT: macro factors closed; a trend-state model locked on to jump days (bottleneck). **No.**

**C15 Combining and shrinking forecasts** (Bates-Granger, Timmermann, James-Stein; Two Sigma for premia)
- Read: review https://arxiv.org/pdf/2205.04216 (F, sections used); Two Sigma https://www.twosigma.com/articles/two-sigma-factor-lens-forecasting-factor-returns (S).
- Formulas: best weights S^-1 1 / (1' S^-1 1); in practice w_i = (1/MSE_i) / sum(1/MSE_j). Equal weights often win because estimated weights carry error. James-Stein (M): m + (1 - (k-3) s^2 / sum(x_i - m)^2)+ (x_i - m), k above 3.
- MINT: this is why five lengths with equal weights is sound. Moving weights lost or added nothing in 400 pairs of markets. **Closed.**

**C16 Signals that survive single jumps** (threshold idea of C12 applied to E1's own trend)
- A known weakness: "an old jump holds the long signals up" (fusion/adversary a11). That world did not break the form (+1.2). **Test 1.** This use is my own transfer, not a published rule for trend.

### Learning and honesty
**C17 When is a loss abnormal?** (CFM 2017)
- Read: https://arxiv.org/pdf/1707.01457 (F).
- Formula, ten-year record, 5% level: depth = 1.50 x yearly swing / Sharpe; length = 2.14 / Sharpe^2 years. Example at Sharpe 1 and a 10% swing: 15% deep, 2.1 years long. Fat tails make both larger.
- For MINT: at Sharpe 1 and a 30% book swing the depth limit is 45%. The brake at 15% therefore is not evidence that a trend book is broken; it is a cut of exposure. This agrees with MINT's own finding.
- MINT: not found in the ledgers. **Test 6.**

**C18 Change detection** (Wald, Page, Adams-MacKay 2007, Shin-Ramdas-Rinaldo)
- Read: https://arxiv.org/pdf/0710.3742 (F); https://arxiv.org/pdf/2203.03532 (F, first part); https://arxiv.org/pdf/1605.04772 (F, abstract).
- Formulas: Page M_n = LR_n x max(M_(n-1), 1); Shiryaev-Roberts M_n = LR_n x (M_(n-1) + 1); stop at 1/a for a mean time between false alarms of at least 1/a. Adams-MacKay: growth P(r+1) = P(r) p(x|r)(1 - H), new start P(0) = sum P(r) p(x|r) H, H = 1/mean life. Wald: accept at log((1-b)/a), refuse at log(b/(1-a)) (M).
- MINT: change-point filter and CUSUM built (grand3/learner, refine/adapt). Limit found there: from Sharpe 1 to 0 takes 40 months at one false alarm in 20 years. **No cleverer rule; only test 6.**

**C19 Count the tries** (Bailey and Lopez de Prado)
- Read: formulas as quoted by others, e.g. https://arxiv.org/html/2611.14539v1 (S).
- Formula: hurdle SR0 = sqrt(V)[(1 - .5772) z(1 - 1/N) + .5772 z(1 - 1/(N e))], V the spread (variance) of the tries' Sharpes. Score = Phi[(SR - SR0) sqrt(T - 1) / sqrt(1 - skew SR + (kurt - 1)/4 SR^2)], SR per day. The bracket is 2.53 for 100 tries, 3.05 for 500, 3.56 for 3,000.
- MINT: done for older rules (resurrect, fundamental), not found for E1. **Test 7.**
- Also: strategy risk (chance that the hit rate falls under the needed one; M): Sharpe = sqrt(n)[(g - l)p + l] / [(g - l) sqrt(p(1 - p))], g gain and l loss (negative) per bet, n bets a year. Stop rule: look at about 1/e of the tries, then take the first better one (M). Meta-labels: closed in MINT.

**C20 Published ideas fade** (McLean-Pontiff 2016; CFM's Falck, Rej, Thesmar 2021)
- Read: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (S); https://arxiv.org/pdf/2105.01380 (F, first part).
- Facts: 97 stock signals, 26% lower outside the sample, 58% lower after publication. CFM, 72 signals: Sharpe down by about half; publication year explains 30% of the difference between signals; ease of arbitrage adds little.
- MINT: planning at about half of the past is in line with this. **Keep.**

**C21 Timing luck** (Newfound Research)
- Read: https://blog.thinknewfound.com/2018/01/quantifying-timing-luck/ (S). Fact: one example gave 9.6 to 12.2% a year from the date of reset alone. Cure: overlapping books on different dates.
- MINT: E1 uses four hours of the day. Refined CORE's figure was found to be mostly luck of the hour. For E1 I found no run over all start hours. **Test 2.**

**C22 Adverse selection** (Jane Street guide)
- Read: https://www.janestreet.com/static/pdfs/trading-interview.pdf (S). Fact: trades look better than they are when the other side chose them; worse when value is hard to know. No formula seen.
- MINT: resting orders and crash orders carry this risk. Resting orders wait for their paper test. **Nothing new.**

## 2. Institutions: documented facts only
| Firm | Documented | Source, reading |
|---|---|---|
| Renaissance | Never overrides the model (Simons, 2014 talk). Senate panel: could borrow $17 per dollar; 26 to 39 million trades in a year. Peter Brown: unlevered models give "modest returns with very low volatility". Firm called the options' leverage non-recourse and lawful. "Right 50.75%" is a second-hand Mercer quote in Zuckerman's book. Nothing found from Patterson | [Benzinga](https://benzinga.com/markets/equities/25/04/44916664/jim-simons-stood-by-one-quant-investing-rule-that-helped-him-earn-66-returns-for-30-years-you-ju), [Institutional Investor](https://www.institutionalinvestor.com/article/2bsuamnlt0kurlbe1iww0/portfolio/the-morning-brief-the-secret-to-medallions-returns-leverage), [hearing](https://www.govinfo.gov/content/pkg/CHRG-113shrg89882/html/CHRG-113shrg89882.htm), S |
| D. E. Shaw | Leverage and risk are different; quality of financing matters; investors overlook the path | C10, S |
| Two Sigma | Mixture model on its factor lens for regimes; shrinks past Sharpes for long-term premia, slightly more weight on recent years | C14, C15, S |
| Citadel | 500 stress tests a day, over 50,000 instruments on its risk screens (encyclopedia); lost a third of its capital to withdrawals after 1994, then sought longer commitments | [Wikipedia copy](https://wikipedia.com/wiki/Citadel_LLC), [Risk.net](https://www.risk.net/awards/7755351/lifetime-achievement-award-ken-griffin), S |
| Citadel Securities | Market maker, about 20% of US stock trades (secondary). No usable method found | search extract, S |
| Jane Street | Teaches expected value and adverse selection | C22, S |
| Bridgewater | All Weather balances assets by reaction to growth and inflation; in 2013 it had underestimated rate risk and cut it | [State Street](https://www.ssga.com/us/en/institutional/insights/the-all-weather-portfolio-built-for-any-forecast), [Bloomberg](https://www.bloomberg.com/news/articles/2013-08-14/dalio-patched-all-weather-s-rate-risk-as-u-s-bonds-fell), S |
| Man | Size by swing; learned choice of execution program, slippage -10% | C6, C11, S |
| AQR | Live costs far under old estimates; aim portfolio (Pedersen) | C2, C5, S |
| CFM | Square-root impact, no-trade threshold, loss limits by Sharpe, decay of signals | C1, C3, C17, C20, F |
| Millennium | Capital halved at -5%, usually out at -7.5% (press) | C8, S |
| Point72 | No reliable figure found | - |

## 3. Ranked tests, not found in MINT's ledgers or reports
Search was by keyword, so a test filed under another name may exist. Every test: plan first, one setting, data to 30 June 2025, rival = smaller E1 at equal swing and equal worst fall. Hopes are my judgement.

1. **Jump-proof trend (a part of the form).** In `move(q,L)` replace price ratios by sums of clipped daily log moves: r* = max(-3s, min(3s, r)), s = swing known the day before; signal = sum over L of r*, times (30/L)^.5. Entry, strength and exit use it; sizes, 200-day average and account returns stay on real prices. Bitcoin only. Measure: made-up worlds with jumps and ordinary ones, then the past. Danger: real rises often begin with a jump. Hope: small, sign unknown.
2. **Start hour (honest figure, steadier result).** Run E1 at the six shifts of `M.p[::6]` (0 to 5 hours), then all 24 hours x 5 lengths. Report mean, spread and rank of the shift in use. Adopt more hours only if the spread shrinks by more than the added order cost. Hope: same mean, less luck. Order count matters under $50,000.
3. **Crash dollars in T-bills on calm days (capital use).** Each day forecast by C13 the chance p of a day fall of 10% or more. Keep crash dollars in T-bills when p is under its own past 50% point, else at the exchange; 24 hours to move, both ways. First the ceiling: at most the .26 to .4 a year now given up, about half of it kept. Stop if missed crash fills cost more than the interest gained. Hope: under .2.
4. **Fall forecast by paths (planning).** Filtered history of the account with E1's rules applied inside the path: 10,000 paths of 12 months, losses beyond the 95% point of z drawn from the fitted curve. Score one-day 99% limits, 30-day and 12-month falls on rolling years against block draws. Use to set the account's size, never as a claim of return.
5. **Swing without up-jumps (size).** s^2 = 20-day-half-life mean of TBPV from hourly prices plus only the *negative* jump part. Gate one: 30-day QLIKE better than today's estimate by two errors on coins not used before. Only then sizes. Hope: low; the plain version lost 3.1 (2.7).
6. **Evidence alarm (monitor only, on made-up histories).** Flag a review when depth > 1.50 swing/SR or length > 2.14/SR^2, with SR the planned Sharpe. Compare false alarms and delay with the existing CUSUM and change-point filter. Never cuts size.
7. **Hurdle for E1 (planning).** Deflated score with N = 100, 500, 3,000 and V from the ledgers' tries, own skew and kurtosis. States how much of 28.66 and 25.84 could be choice.

**Not worth coding:** zone width, slicing, fund-style loss steps, fading-speed weights, regime mixtures, learned execution, moving weights (cards C1, C2, C4, C6, C8, C14, C15).
