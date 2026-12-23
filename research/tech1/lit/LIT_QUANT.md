# Literature review 2: professional quant methods (23 Dec 2026)
**How each source was read.** `[T]` = full text opened, the relevant sections and tables read (not every page). `[A]` = only the abstract or search-engine extracts, not the paper. **No paper was read end to end.** NBER, BIS, SSRN, journal and author pages are blocked here (shell and web tool), so most of the classic papers named in the brief are `[A]`. Only arXiv could be opened. Numbers not seen in a source are written "not seen".

**Locked-data note.** Three opened papers report averages reaching past 30 Jun 2025 (Borri et al. to Sep 2025, Etienne et al. to Aug 2025, Singha et al. to Sep 2025). No prices were downloaded. "Carry Sharpe negative in 2025" is therefore partly locked-period knowledge: do not use it to choose a rule.

## Summary
| # | Method | Published result holds up? | MINT has done it? | New for MINT? | Priority |
|---|---|---|---|---|---|
| 1 | Cubic trend: strong trends reverse | yes in futures, cross-validated | partly | the fixed shape is | **1** |
| 2 | Slow/fast disagreement states | mixed | looks not done as a state rule | partly | **2** |
| 3 | Partial trading / cost-derived band | theory solid | 0.1 and 0.2 bands tried | rule, not information | **3** |
| 4 | Jump model on/off | shares yes, **gold no** | two-state model, invalid test | method only | 4, expect failure |
| 5 | Path continuity, trend fit (R2) | shares only | not found | yes, small | 4 |
| 6 | Five-year value | weak and slow | not found | yes | no power on 2 assets |
| 7 | Volatility targeting | tail risk yes, Sharpe only in shares and credit | in use | no | closed |
| 8 | Carry | yes, shrinking in crypto | in use | no | closed |
| 9 | Kelly, HRP, experts | rules, not information | planner, dynamic weights failed | no | low |
| 10 | Crypto trend factor | **fails a code audit** | coins failed | no | avoid |

## Evidence
| Topic | Source | What it reports |
|---|---|---|
| Trend | Moskowitz, Ooi, Pedersen 2012 [A] ([AQR](https://www.aqr.com/Insights/Research/Journal-Article/Time-Series-Momentum)) | 58 futures and forwards, all positive, 52 significant at 5%; lasts about a year, then partly reverses |
| | Huang, Li, Wang, Zhou 2020 [A] ([SMU](https://ink.library.smu.edu.sg/lkcsb_research/6550)) | Little evidence asset by asset, in or out of sample. Pooled t-value is below bootstrap critical values. Profit about the same as a rule using each asset's past average return |
| | Kim, Tse, Wald 2016 [A] ([record](https://econpapers.repec.org/RePEc:eee:finmar:v:30:y:2016:i:c:p:103-124)) | Without volatility scaling, alpha not significantly different from buy and hold. A secondary summary gives 1.27% scaled, 0.41% unscaled ([Quantpedia](https://quantpedia.com/deconstructing-the-time-series-momentum-strategy/)) |
| | Hurst, Ooi, Pedersen 2017 [A] ([copy](https://vip-fairmodel.its.yale.edu/ec439/hurst.pdf)) | 67 markets, 1880-2016, average Sharpe per market about 0.4 before costs |
| | Lempérière et al. 2014 [T] ([arXiv](https://arxiv.org/pdf/1404.3274)) | Futures since 1960: Sharpe 0.8, before costs; commodities 0.80. Flat since 2011, within historical norms. Trends of about three days decayed since 1990 |
| | Levy, Lopes 2021 [T] ([arXiv](https://arxiv.org/pdf/2106.08420)) | Simple rule: 0.50 for Jul 2010-Sep 2020, about 40% below its whole sample, net of costs. Their learned version: 1.10-1.18 |
| | Etienne et al. 2025 [T] ([arXiv](https://arxiv.org/pdf/2510.23150)) | Aug 2015-Aug 2025, by look-back: 20d 0.20, 60d 0.21, 125d 0.21, 250d 0.42, 500d 0.47. Written by an industry team |
| Strong trends | Schmidhuber 2020 [T] ([arXiv](https://arxiv.org/pdf/2006.07847)); Safari, Schmidhuber 2025 [T] ([arXiv](https://arxiv.org/pdf/2501.16772)) | 24 futures, 30 years: next return = a + b·φ + c·φ³, b 1.29% (t 3.0), c -0.62% (t 2.7). R2 1.03 bp out of sample, 3.98 bp over ten horizons. b is shrinking, estimated to reach zero between 2010 and 2030; c is stable |
| Slow/fast | Goulding, Harvey, Mazzoleni 2023 [A] ([JFE](https://www.sciencedirect.com/science/article/abs/pii/S0304405X23001034)); "Breaking Bad Trends" 2024 [A] ([FAJ](https://www.tandfonline.com/doi/abs/10.1080/0015198X.2023.2270084)) | Agreement of slow and fast signals carries information in share indexes. Follow-up on 43 assets: more trend breaks after 2008 explain weaker trend results. Gold figures not seen |
| | Wood, Roberts, Zohren 2021 [T] ([arXiv](https://arxiv.org/pdf/2105.13727)) | 1995-2020 futures, no costs: 12-month 0.94, 50/50 mix with one month **0.89**, one month 0.48. Network with change-point module 2.16, but its advantage fades above about 2 bp of cost |
| Crypto | Liu, Tsyvinski [A] ([NBER](https://www.nber.org/papers/w24877)) | Strong trend effect; attention predicts returns. Coefficients not seen |
| | Liu, Tsyvinski, Wu [A] ([NBER](https://www.nber.org/system/files/working_papers/w25882/w25882.pdf)) | Market, size and momentum factors; two-week winners minus losers 3.3% a week |
| | Borri, Liu, Tsyvinski, Wu 2026 [T] ([arXiv](https://arxiv.org/pdf/2510.14435)) | After 2020 (own authors): momentum 2.1% a week (t 3.70), size -0.9% (t -1.69, was -2.3%). Sorts before trading costs |
| | Baybutt 2024 [T] ([arXiv](https://arxiv.org/pdf/2405.15716)) | On a realistic coin panel two-week momentum gives 1.5% a week, Sharpe 0.78; few characteristics work |
| | Pang, Wang 2026 [T] ([arXiv](https://arxiv.org/pdf/2611.01951)) | Audit of the crypto trend factor of Fieberg et al.: Sharpe 2.08 falls to **0.01** after corrections; net return at lowest cost -0.87% a week. Milder on a cleaned coin list (1.21) |
| | Technical trading study [A] ([Springer](https://link.springer.com/article/10.1007/s10479-019-03357-1)) | No predictability for Bitcoin out of sample from mid-2018; other coins yes |
| Carry | Koijen et al. [A] ([JFE copy](https://spinup-000d1a-wp-offload-media.s3.amazonaws.com/faculty/wp-content/uploads/sites/3/2019/04/Carry.pdf)) | Average Sharpe 0.78 per asset class, about 1.1 combined |
| | Schmeling, Schrimpf, Todorov [A] ([BIS](https://www.bis.org/publications/working-paper-1087-crypto-carry)) | Average above 10% a year, at times above 40%. Driven by small trend-chasers and scarce arbitrage money. High carry predicts price crashes |
| | Borri et al. [T], above | Carry Sharpe 6.45 for 2020-25, 4.06 from 2024, negative in 2025; funding averages about 8% |
| Trading | Gârleanu, Pedersen 2013 [A]; formula through Davis 2024 [T] ([arXiv](https://arxiv.org/pdf/2303.14533)) | Commodity futures: better net returns than simpler benchmarks. Sharpe values not seen |
| | de Lataillade et al. 2012 [T] ([arXiv](https://arxiv.org/pdf/1203.5957)); Muhle-Karbe et al. 2017 [T] ([arXiv](https://arxiv.org/pdf/1612.01302)) | With costs proportional to trade size a **band** is optimal: trade only to its edge |
| Value | Asness, Moskowitz, Pedersen 2013 [A] ([copy](https://w4.stern.nyu.edu/facdir/lpederse/papers/ValMomEverywhere.pdf)) | Value plus momentum across all markets: Sharpe 1.45 |
| | Baltussen, Swinkels, van Vliet 2021 [A] ([record](https://pure.eur.nl/en/publications/global-factor-premiums/)) | 1800-2016: commodity value t 2.76; commodity **trend** shows significant decay out of sample |
| Regimes | Shu, Yu, Mulvey 2024 [T] ([arXiv](https://arxiv.org/pdf/2402.05272)) | 1990-2023, 10 bp costs, Sharpe hold / hidden Markov / jump: S&P 0.48/0.54/0.68, DAX 0.30/0.35/0.44, Nikkei 0.12/0.19/0.31 |
| | Shu, Yu, Mulvey 2024b [T] ([arXiv](https://arxiv.org/pdf/2406.09578)) | **Gold** 2007-23: hold 0.43, jump **0.12**, jump plus trees 0.31. Worst fall 44.6% to 21.6% |
| Volatility | Moreira, Muir 2017 [A] ([NBER](https://www.nber.org/system/files/working_papers/w22208/w22208.pdf)) | US shares: alpha 4.9%, Sharpe +25% |
| | Cederburg et al. 2020 [A] ([record](https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117)) | 103 share strategies: no systematic gain, generally worse in real time |
| | Harvey et al. 2018 [A] ([copy](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf)) | 60+ assets: Sharpe gain in shares and credit, negligible in bonds, currencies, commodities; fewer extreme returns everywhere |
| Sizing, mixing | Poluri [A] ([SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7549165)) | Best Kelly share about S/(S+1), S = trades × (Kelly fraction)². Half Kelly needs about 0.7/k² trades |
| | Remlinger et al. 2023 [T] ([arXiv](https://arxiv.org/pdf/2111.15365)) | Online mixing beats single models, on many shares with 13 models |
| | HRP: [thesis](https://research.cbs.dk/files/76452070/1332322_Master_Thesis_Hierarchical_Risk_Parity.pdf) [A] | Lower variance in simulation, behind minimum variance in walk-forward tests. Original paper not seen |
| Path | Da, Gurun, Warachka 2014 [A] ([CFA digest](https://rpc.cfainstitute.org/research/cfa-digest/2015/03/frog-in-the-pan-continuous-information-and-momentum-digest-summary)) | US shares, six months: 5.94% after smooth rises, -2.07% after jumpy ones |
| | Baltas, Kosowski [A] ([SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2140091)) | Better volatility estimates and trend detection cut turnover by over a third; no significant change in performance |
| | 52-week high, commodity futures [A] ([GCARD](https://www.jpmcc-gcard.com/wp-content/uploads/2018/05/GCARD_Summer_2018_RDA_Fuertes_Momentum.pdf)) | Beats ordinary momentum across commodities. No Bitcoin study found |
| Gold hours | Blose, Gondhalekar, Kort 2018 [A] ([Springer](https://link.springer.com/10.1007/s12197-017-9403-0)) | Overnight returns positive, day returns negative. Their 2014 paper (1985-2012): the gap has weakened substantially |
| Gold rule | Singha et al. 2025 [T] ([arXiv](https://arxiv.org/pdf/2511.08571)) | Sharpe 2.88 and worst fall 0.52% beside 43% a year at 15% volatility. Not credible: figures do not fit together, cost 0.7 bp |

Not found: a trustworthy source for the original Han, Zhou, Zhu trend factor.

## The eight questions
| Method | Why it should work | Information | Survived? | Depends on | MINT did it? | New? | Free data? |
|---|---|---|---|---|---|---|---|
| Trend | Slow reaction, herding | Own price | Yes when pooled, weaker after 2009; doubtful per asset | Many markets, volatility scaling | Yes, all horizons | No | Yes |
| Cubic trend | Value buyers fight obvious trends | Trend t-value, ten horizons | Cross-validated; not on unseen later years | Tiny R2, daily turnover | Bins planner: -4.2 and -0.3; "strength adds -0.4" | Fixed shape from other markets | Yes |
| Slow/fast | One reacts late, one falsely | Two look-backs | Shares yes; plain mix did not help futures | State averages are noisy | Look-back mixes, not this rule | Partly | Yes |
| Jump model | Calm and bad periods persist | Downside deviation, Sortino | Shares yes, gold no | Jump penalty, few switches | N10 invalid | Method | Yes |
| Change points | Drop a broken trend quickly | Price | Yes before costs | Under about 2 bp | U3 drop rule missed its mark | Little | Yes |
| Carry | Paid for bearing risk | Futures slope, funding | Yes, thinner since 2024 | Exchange risk | Yes, a main book | No | Yes |
| Aim / band | Less cost for the same signal | None | Theory; net gain in commodities | Signal decay and cost | Fixed bands | The rule | Yes |
| Value | Overreaction over years | Price five years ago | Weak but positive | Many assets, patience | Not found | Yes | Yes (Bitcoin about 2 independent spans) |
| Volatility-managed | Risk moves faster than reward | Realised variance | Not in real time | Turnover, leverage | Yes | No | Yes |
| Kelly | Growth-optimal | Forecast odds | A rule only | An actual edge | Planner, clue sizing failed | No | Yes |
| HRP / experts | Less estimation error | Covariances, past scores | Mixed | Many assets or models | Dynamic weights: +1.5, then -0.3 | No | Yes |
| Path quality | Gradual news is overlooked | Share of up days, R2 | Share cross-sections | Large cross-section | Not found | Yes | Yes |
| 52-week high | Anchoring | Distance to high | Shares, commodities | Cross-section | Distance is a control in Family A | Little | Yes |
| Gold day/night | High opening prices | Open and close | Weakened | Two trades a day | "Session effects" used | No | Yes |

## Contradictions between MINT's results and the published evidence
1. **Big winners against reversing strong trends.** MINT earns 110% (Bitcoin) and 133% (gold) of profit from its five best trades, so cutting strong trends should hurt. The cubic model says expected return turns negative above a trend t-value of about 1.4 (from the table above; 1.9 at the best horizons). Its sample has no Bitcoin. MINT's failed strength tests leave this open, because they fitted the shape on one asset. This is the sharpest disagreement worth testing.
2. **Speed.** MINT's Bitcoin rule uses 30 days; futures evidence favours 3-12 months, recently 250-500 days. Crypto evidence favours one to a few weeks. Bitcoin and gold should not be assumed to share one horizon.
3. **Volatility sizing.** Published: helps shares, negligible for commodities. MINT: Bitcoin +4.8 (error 2.7), gold -0.1. Gold agrees; Bitcoin is suggestive, not proved.
4. **Crypto momentum.** Published 2.1% a week after 2020; MINT's coin test: Sharpe 0.65, p 0.029, neighbour negative. The published sorts exclude costs, and the audit shows how much implementation decides.
5. **Regimes.** Published jump-model gains are in shares. The authors' own gold result is a loss of Sharpe. It agrees with MINT finding no separate gold trend state.
6. **Proof.** Huang et al. fit MINT's position well: the trend rule may be a way of holding rising assets. Compare every version with holding at equal risk, not only with zero.

## Exact formulas worth reproducing
**1. Cubic trend** [T]. Daily normalised return R̂ = (R - μ)/σ, from training data only.
`φ_T(t) = Σ_n w_T(n)·R̂(t-n)`, `w_T(n) ∝ n·exp(-2n/T)`, scaled so `Σ w² = 1`; T = 2,4,…,1024 days; cap φ at ±2.5.
`E[R̂(t+1)] = a + b·φ + c·φ³`; sign changes at `sqrt(-b/c)`. Horizon form: `b·f_k`, `f_k = 1-(k-6)²/25`, T = 2^k, b ≈ 2.0%, c ≈ -0.6%.
**2. Partial trading** (Gârleanu, Pedersen as restated by Davis [T]; costs = λ × risk).
`w_t = (1 - a/λ)·w_{t-1} + (a/λ)·aim_t`, with w_{t-1} after price drift
`aim_t = Σ_{τ≥0} (1-z)·z^τ·E_t[Markowitz_{t+τ}]`, `z = a/(a+γ)`
`a = [-(γ(1-ρ)+λρ) + sqrt((γ(1-ρ)+λρ)² + 4γλ(1-ρ)²)] / (2(1-ρ))`
My derivation: a signal fading by share d a day gets weight `1/(1 + a·d/γ)`, so slow signals count more. Davis's parameters: a/λ = 0.0303 a day.
**3. Cost-derived band** [T], for proportional cost ε, frictionless weight π, signal F, risk aversion γ. I dropped the paper's cross term `-2π(1-π)·π_F·σ_F/σ_S` (assumes signal and price shocks are unrelated; restore it for a trend signal):
`half-width = ε^(1/3)·[ (3/(2γ))·( π²(1-π)² + π_F²·σ_F²/σ_S² ) ]^(1/3)`; trade only to the band's edge.
**When partial trading beats a band:** quadratic costs, i.e. market impact of large orders. MINT pays proportional costs, so theory favours the band. Bitcoin's band should exceed gold's by (0.10/0.05)^(1/3) = 1.26 times, other things equal. The formula assumes a smoothly moving target; an on/off rule is a different problem.
**4. Jump model** [T]. Minimise `Σ ½‖x_t - θ_{s_t}‖² + penalty·Σ 1{s_t ≠ s_{t-1}}`; features: downside deviation (half-life 10 days), Sortino (20, 60). Two states, 3,000-day window, parameters refitted every six months, penalty chosen by validation Sharpe, live state from the last dynamic-programming step.
**5. Commodity value** [A]. `log(average spot price 4.5 to 5.5 years ago / spot today)`. Currency definition not confirmed.
**6. Trend mix** [T]. `(1-w)·sign(12-month return) + w·sign(1-month return)`.
**7. Path continuity**, from memory, not verified: `sign(past return) × (% down days - % up days)`; lower is smoother.

## Suggested pre-registered tests
1. **Cubic trend.** Fit b, c and the shape on practice futures before 2015, freeze, apply once to exam futures and to Bitcoin and gold. Passes only if it beats today's trend at equal risk **and** keeps the five biggest winners. Expect small gains: R2 is a few hundredths of a percent.
2. **Slow/fast states.** Four states (12-month × 1-month sign), one size per state, estimated on practice markets. Must beat a plain mix, which already failed to help futures.
3. **Cost-derived band.** One formula, no search. Outcome is cost saved at equal risk; easiest to measure, small ceiling.
