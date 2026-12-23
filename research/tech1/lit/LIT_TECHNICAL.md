# TECH-1 literature, part 1: chart patterns, machine reading of charts, overfitting (23 Dec 2026)
**Published work supports "some patterns change the distribution of returns". It does not support "patterns make money after costs".** No source found here shows a classic chart pattern earning a profit after costs on data later than its own study.

**How each source was read:** **F** full text. **P** main sections and tables. **A** abstract only (some through a search extract). **X** search-engine extract of the paper or of a secondary page: not read, check before relying on it. This container could reach arxiv.org only. NBER and the course-page copies were refused, so **Lo et al., Bajgrowicz & Scaillet, Gu et al. and Jiang et al. were not read in full**.

## 1. Evidence
| Source | Read | What was found | Limits |
|---|---|---|---|
| [Lo, Mamaysky, Wang 2000](https://www.nber.org/papers/w7613) | A + X | US shares 1962-96. Ten patterns found by kernel smoothing; several "provide incremental information" | Compares distributions. Not a profit, cost or direction test |
| [Savin, Weller, Zvingelis 2007](https://ideas.repec.org/a/oup/jfinec/v5yi2p243-265.html), head and shoulders | A | S&P 500 and Russell 2000, 1990-99. Predicts excess returns (5-7% a year), "little or no support" for stand-alone trading | Filters came from an analyst's own picks |
| [Chang & Osler 1999](https://ideas.repec.org/a/ecj/econjl/v109y1999i458p636-61.html), currencies | A | 1973-94. Profitable, but "dominated by simpler trading rules" | A later survey says some currencies only (X) |
| [Dawson & Steeley 2003](https://ideas.repec.org/a/bla/jbfnac/v30y2003i1-2p263-293.html), UK repeat of Lo et al. | A | FTSE 100/250, 1986-2001. Returns less influenced by patterns than in the US | Exact results not seen |
| [Leigh et al.](https://stars.library.ucf.edu/scopus2000/643), bull flag | A | NYSE index, 60-day template, 5-day horizon: better than random choice | One index; costs not seen |
| Bulkowski ([own site](https://thepatternsite.com/FailureRates.html)) | X | His page says patterns fail 2-4 times more often than in the past (about 14,000 patterns, 1991-2008) | No peer-reviewed check found. Use as prior only |
| [Zhang 2026](https://arxiv.org/abs/2612.02302), pre-registered | F | 12 US names and funds, 2019-26. 0 of 18 claims and 0 of 696 grid cells supported. Channel breakouts **reverted**: long -12.6, short -42.5 bps a session. Squeezes came before smaller moves (67 v 138 bps) | One author; next-session payoff; discovery window only for breakouts; head and shoulders not tested |
| [Miller et al. 2019](https://www.bohrium.com/paper-details/identification-of-technical-analysis-patterns-with-smoothing-splines-for-bitcoin-prices/812801787185594369-1203), Bitcoin | A | 1-minute data, smoothing splines: some patterns beat unconditional trading | Costs and later data not seen |
| [Sullivan, Timmermann, White 1999](https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691) | A | Reality Check over the whole rule set, 100 years of the Dow | Result for the best rule not seen here |
| [Bajgrowicz & Scaillet 2012](https://econpapers.repec.org/RePEc:eee:jfinec:v:106:y:2012:i:3:p:473-491) | A + X | 7,846 rules, Dow 1897-2011. Winners could not have been picked in advance; low costs remove even the in-sample profit | Break-even figures not seen |
| [Sermpinis et al.](https://arxiv.org/abs/1811.06766) | P | 21,000 rules, 12 markets, costs 25-50 bps. Good out of sample in 2006-09, negative in 2010, patchy after. Break-even costs trend down | Contradicts the row above; much of the gain is 2008-09 |
| [Hudson & Urquhart 2021](https://centaur.reading.ac.uk/85715), coins | A | Nearly 15,000 rules, break-even above usual costs, but **no out-of-sample predictability for Bitcoin**; other coins keep some | Figures not seen |
| [Park & Irwin 2007](https://ideas.repec.org/a/bla/jecsur/v21y2007i4p786-826.html), survey | A | 95 modern studies: 56 positive, 20 negative, 19 mixed | Snooping and cost problems |
| [Jiang, Kelly, Xiu 2023](https://economics.yale.edu/research/re-imagining-price-trends) | A + X | Picture network on share charts. Gross Sharpe up to 7.2 equal weight, 1.7 value weight | Thousands of shares, long-short |
| [Chen et al. 2026](https://arxiv.org/abs/2611.23723), re-runs that network, 2001-25 | P | Gross Sharpe 4.46 equal, 1.82 capped value weight. **After 10-20 bps: 2.11 and -0.62.** Strongest in hard-to-trade shares; their own signal is largely a rebound of recent losers | Authors promote a rival model |
| [Life cycle of a chart signal, 2026](https://www.tandfonline.com/doi/full/10.1080/0015198X.2026.2762040?af=R) | X | Same network: Sharpe 10.97 in 2001-05, 3.34 in 2019-23 | Paywalled |
| [Zhou 2026](https://arxiv.org/abs/2612.22999) | A | Numbers do as well as pictures for volatility; dark mode doubles picture error (.355 to .731) | Volatility, not direction |
| [Gu, Kelly, Xiu 2020](https://www.nber.org/papers/w25398) | A | Trees and neural nets best, sometimes double regression strategies | Shares, about 1 month |
| [Avramov et al. 2023](https://econpapers.repec.org/RePEc:inm:ormnsc:v:69:y:2023:i:5:p:2587-2619) | A | Machine-learning profit falls sharply without microcaps and distressed shares, and again after costs | |
| [Lim et al. 2019](https://arxiv.org/abs/1904.04912), deep momentum | P | 88 futures. Sharpe 2.91 v 1.39 for sign-of-return, **before costs**. Better only to 2-3 bps. At 10 bps: -5.31; with turnover penalty 0.91 v 0.86 | Gold inside the set, not separate |
| [Wood et al. 2021](https://arxiv.org/abs/2105.13727), change points | P | 50 futures, 1995-2020. 1.62 to 2.16 before costs; fades beyond 2 bps | Same research group |
| [Rahimikia et al. 2026](https://arxiv.org/abs/2511.18578), foundation models | P | Ready-made models poor, not consistently better than strong benchmarks. All shown go negative at 40 bps a day | Cost charged on holdings, so harsh |
| [Upadhyay 2026](https://arxiv.org/abs/2611.12141), pre-registered | A | 5 models, two index futures: 0 of 160 cells beat "no change" | Intraday only |
| [Bitcoin machine learning 2026](https://arxiv.org/abs/2606.00060) | P | Hourly, 27 folds. Every naive model loses at 10 bps. With a cost filter, no significant gain over holding (Holm p .89 or more) | |
| [Singha et al. 2025](https://arxiv.org/abs/2511.08571), gold trend | P | Claims Sharpe 2.88, worst fall 0.52% | Assumes 0.7 bps a round trip; raw return 2.6% a year; not peer reviewed. Not credible without a repeat |
| Osler [2003](https://econpapers.repec.org/RePEc:bla:jfinan:v:58:y:2003:i:5:p:1791-1819), [stop cascades](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.html) | A | Real currency orders: take-profits sit on round numbers (reversal), stops just beyond (acceleration) | Bank order book, not public |
| [Chung & Bellotti 2021](https://arxiv.org/abs/2101.07410) | P | Prices bounce off old levels more than shuffled prices do; fades with time | Euro, one share, Brent, 2018, minutes. No profit test |
| [McLean & Pontiff 2016](https://www.bc.edu/content/bc-web/schools/carroll-school/news/2017/pontiff-paper.html) | A | 97 predictors: 26% lower out of sample, 58% lower after publication | |
| [Chen et al. 2025](https://arxiv.org/abs/2212.10317) | A | About 50% remains later, whether peer-reviewed or mined | |
| [Harvey, Liu, Zhu 2016](https://econpapers.repec.org/RePEc:nbr:nberwo:20592) | A | A new factor needs t above 3.0 | |
| [Backtest overfitting (PBO)](https://papers.ssrn.com/abstract=2326253), [deflated Sharpe](https://papers.ssrn.com/abstract=2460551) | A | Correct for the number of tries and for odd-shaped returns | A [2026 test](https://arxiv.org/abs/2608.23808) (A) of a score built on them found no link with later results (.013, p .40) |

Not found: a peer-reviewed test of flags, wedges or cup-and-handle on many markets; any chart-pattern study on gold; a costed picture-network study on coins; the Hsu et al. papers.

## 2. The eight questions
| Method | Why it should work | Information | Evidence | Later data? | Depends on | MINT did it? | New for MINT? | Free data? |
|---|---|---|---|---|---|---|---|---|
| Classic patterns | Clustered orders, slow reaction | Price, volume | Information yes, profit weak | Weaker in the UK; unprofitable alone in the US | Low cost, honest confirmation | No | **Yes**, but part is trend | Yes |
| Breakout or fakeout | Stops beyond levels | Price; ideally orders | Mechanism good; daily breakouts reverted in Zhang | Not shown | Knowing the orders | Order flow yes, breakouts no | Partly | Price yes, orders no |
| Support and resistance | Take-profits at round numbers | Price | Good, intraday currencies | Not shown | Speed | No | Yes, small | Daily yes |
| Mass technical rules with false-discovery control | Trend | Price | Mixed | Mostly fails; Bitcoin fails | Costs | Yes (trend at all horizons, votes) | No | Yes |
| Picture network | Finds shapes nobody named | Price, volume | Strong before costs | Yes, decaying | Many small shares, weekly turnover | No | Yes; expect little on few liquid markets | Yes, survivors only |
| Trees and nets on facts | Interactions | About price and firm | Strong for shares | Weaker after limits | Microcaps, costs | Small trees on futures failed | Little | Part |
| Deep momentum, change points | Learns speed and sizing | Price | Strong before costs | Same group only | Under 2-3 bps | Learned votes failed; change points not listed | Change points only | Yes |
| Foundation models | Patterns shared across series | Price | Negative | No | - | No | New but poor odds | Yes |
| Statistical arbitrage | Temporary mispricing | Relative prices | Not reviewed in depth | - | Shorting, costs | Strong v weak coins and funds failed | No | Yes |

## 3. Contradictions between MINT's results and the published evidence
| MINT | Published | Likely reason |
|---|---|---|
| 30-day Bitcoin rule, Sharpe 1.18 (THREE-1) | Hudson & Urquhart: no out-of-sample predictability for Bitcoin | **Real disagreement.** Different years and rule choice; MINT's rule may owe something to selection. It needs the forward test |
| Learned futures votes: finalist Sharpe .20 (V2) | Deep momentum 2.9 | Mostly costs: published gain is gone above 2-3 bps, MINT pays 4 |
| Gold direction "not above 0" | Gold trend paper 2.88 | Paper assumes 0.7 bps and is unreplicated; trust MINT |
| One-day losers -1.5 (Sharpe) | Rebound of recent losers drives the 2026 chart model | That profit sits in hard-to-trade shares and vanishes in larger ones after costs |

Agreements: checking hourly lost money (-6.1 points a year), as in the Bitcoin study; MINT's big-win forecast had skill but no profit, the same shape as Savin et al.

## 4. What the detector must copy from Lo et al.
Status: **[X]** seen in search extracts of the paper or a secondary page; **[B]** given in our brief; **[R]** the reviewer's recollection, not seen this session. Someone with access must check [R] and [X] against [the authors' PDF](https://web.mit.edu/wangj/www/pap/LoMamayskyWang00.pdf) before the family A2 run.

1. **Window [X]:** l = 35, d = 3. For each t use P(t)...P(t+l+d-1), 38 days. The d days are the delay before a turning point is known.
2. **Smoother (form confirmed in [2509.15040](https://arxiv.org/abs/2509.15040)):** m_h(x) = sum_s K_h(x-s) P_s / sum_s K_h(x-s), Gaussian K_h(u) = exp(-u^2/2h^2) / (h sqrt(2 pi)).
3. **Bandwidth:** h* minimises CV(h) = (1/T) sum_t (P_t - m_{h,t})^2, where m_{h,t} leaves out day t [R]. Use h = 0.3 h* [B, X]. It was chosen because analysts found h* too smooth, so it is a judgement, not an optimum. Do not copy the 2509.15040 shortcut of a fixed h = 0.3: that is a different thing.
4. **Turning points [R]:** a maximum where the slope of m_h changes from + to -; then take the highest actual price in the day before to the day after. Minima mirrored. They must alternate.
5. **Timing [R]:** the last turning point must fall on day t+l-1, so each pattern counts once. Return starts after day t+l+d-1. MINT: decide at that close, fill at the next open.
6. **Definitions**, E1...E5 consecutive turning points. Bottoms are mirror images.

| Pattern | Rule for the top version | Status |
|---|---|---|
| Head and shoulders | E1 max; E3 > E1 and E3 > E5; E1, E5 within 1.5% of their average; same for E2, E4 | E1/E5 X; E2/E4 R |
| Broadening | E1 max; E1 < E3 < E5; E2 > E4 | X |
| Triangle | E1 max; E1 > E3 > E5; E2 < E4 | X |
| Rectangle | E1 max; tops within 0.75% of their average; bottoms too; lowest top > highest bottom | X |
| Double top | E1 max; Ea = highest later max; E1, Ea within 1.5% of their average; at least 22 trading days apart | X |

7. **Tests [R]:** (a) share of pattern returns in each tenth of the unconditional distribution: Q = sum_j (n_j - n/10)^2 / (n/10), compared with chi-squared, 9 degrees of freedom; (b) Kolmogorov-Smirnov: sqrt(n1 n2/(n1+n2)) max|F1 - F2|. Returns are standardised per share first.

**What must not be copied**
- Standardising with whole-period mean and spread uses the future. Use past data only.
- Standard p-values assume independent returns. Patterns cluster across markets, so use the whole-month resampling already in the rules.
- A pass in A2 means "the distribution differs", perhaps only in volatility. It is not evidence for the textbook direction. Report the mean after volatility scaling beside it.
- Fixed 1.5% and 0.75% bands suit 1962-96 shares. On coins they select quiet spells, on currencies almost anything. Run them as published, and show a volatility-scaled version as a neighbour, not as a second test.

## 5. Suggested changes to the test (dated amendments, before the exam)
1. **Count days, not trades.** Average within market group and day first. In Zhang one rule went from +37.8 bps a trade to -6.9 a session.
2. **Read each pattern with its mirror.** If long and short versions both win or both lose, the pattern has no direction.
3. **Show 1 session beside 5, 10 and 20.** Published chart signals peak within a week and daily breakouts may revert first. Descriptive only.
4. **Picture reader (B4):** the comparison model needs 5-day reversal, liquidity and volatility. Train a number-based reader beside it. Judge it after costs.
5. **Expectation:** halve any practice effect before asking whether it pays costs.
6. **Skip** foundation models and mass rule searches.
