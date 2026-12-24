# What professional research says about falls (team quant)
**How each source was read.** "Paper": I had the full text and read the relevant parts. "Abstract": the abstract page or a listing of it. "Extract": only what a search engine or a summary site showed. The Duke and Lehigh copies could not be opened from this machine. Where a number is missing, I did not see one.

| Source | Finding | Size of effect | Replicated? | Read | In MINT before? |
|---|---|---|---|---|---|
| Moreira & Muir 2017 | Hold less when volatility was high; raises risk-adjusted return | none seen | **Disputed** | extract | yes, it is MINT's sizing |
| Cederburg et al. 2020 | 103 share strategies: no systematic gain in direct comparison; real-time versions usually worse | none seen | it is the rebuttal | abstract | – |
| Barroso & Detzel 2021 | After costs the gain survives only for the whole share market | zero for other factors | supports the rebuttal | abstract | – |
| Harvey et al. 2018 (Man) | Sharpe gain only in shares and credit, negligible in bonds, currencies, commodities; extreme days fewer in 60+ assets | US shares .40 to .48-.51 | tail part broad; Sharpe part agrees with the rebuttal | extract | yes; team 2 tests more |
| Barroso & Santa-Clara 2015 | Size share momentum by its own six-month volatility | Sharpe nearly doubled | same direction in Daniel & Moskowitz; long-short shares only | abstract | **new: BSC** |
| Daniel & Moskowitz 2016 | Momentum crashes come in rebounds after falls with high volatility | Sharpe about doubled | authors report other countries and assets | abstract | crash needs a short side; MINT has none |
| Grossman & Zhou 1993; Cherny & Obłój 2013 | To respect a fall limit, hold in proportion to the cushion above it | theorem | **theory**; Klass & Nowicki 2005: not optimal in steps | abstract | team 2 (account), **CUSHION** (halves) |
| Cont & Tankov 2009 | CPPI floors are broken by price jumps (gap risk) | formulas | sound theory | abstract | – |
| Chekhlov, Uryasev, Zabarankin 2005 | Optimise the average of the worst falls instead of the single worst | method | theory; no edge claimed | abstract | as a ruler only |
| Goldberg & Mahmoud 2016 | Fall size depends strongly on whether losses follow losses | US shares and bonds | consistent with theory | paper, parts | explains MINT's slow drips |
| Kaminski & Lo | Stops always cost money in a random walk; can help if returns persist | +.5 to 1% a month while stopped out, US shares 1950-2004 | theory solid, evidence mixed | abstract | yes, stops failed |
| Han, Zhou, Zhu | 10% stop on share momentum | worst month -50% to -11% | not confirmed that I found; no cost evidence seen | extract | yes, failed |
| Magdon-Ismail et al. 2004 | Expected worst fall from Sharpe, volatility, time | formula; my simulation gives 11.9% against its 12.4% | **mathematics** | abstract (formula from memory, checked) | Part B |
| Bailey & López de Prado 2015 | Recovery takes about 3 times as long as the fall took; ignoring runs of losses understates risk by up to 70% | as stated | theory | abstract | – |
| Rej, Seager, Bouchaud 2017 (CFM) | People underestimate normal falls. 5% bad case: depth 1.5 x volatility / Sharpe, length 2.14 / Sharpe² years | as stated | mathematics | paper, parts | Part B |
| Van Hemert et al. 2020 | Fall rules help **detect managers who lost their skill**; used to cut risk they cut return too | none seen | one group | abstract | the brake |
| Harvey et al. 2019 "Best of strategies" | Puts are the surest protection and the dearest; trend helps in long falls | puts about -7% excess return, from one summary site | broad agreement | extract | team 3 |
| Israelov 2019 (AQR) | Holding less beats protective puts | worst 1% of 250-day falls: -32% with puts, -21% holding less | disputed only by Universa, whose results are not independently audited | extract | team 3 |
| Dao et al. 2016 (CFM) | Trend is itself a cheap hedge against long moves, but blind to sudden ones | – | agrees with Harvey et al. 2019 on long falls | paper, parts | matches MINT's losses |
| Rattray et al. 2020 | 10% in trend, or slower rebalancing, softens a 60/40 fund | about 5 points in average fall; rule versions up to 1 | one group | extract | **CONTRA/CUSHION** are its cousins |
| Lempérière et al. 2014 (CFM) | Trend since 1800; strong signals flatten | Sharpe .72, t about 10; short trends faded | trend itself **replicated** (Hurst et al.: net .76, extract) | paper, parts | **new: STRETCH** |
| Baz et al. 2015 | Trend-firm signal design; the falling response x·exp(-x²/4) is from memory, **not seen in my extracts** | – | convention, not evidence | extract | STRETCH |
| de Lataillade et al. 2012 (CFM) | With proportional costs, trade only to the nearest edge of the band | theorem | mathematics | paper, parts | **new: BUFFER** |
| Baltas & Kosowski | Allow for correlation; continuous signals | turnover -1/3, no significant loss | partly | abstract | team 2 |
| Levine & Pedersen 2016 | Common trend measures are nearly the same thing | – | mathematics | abstract | team 1 (ensembles) |
| Kurth et al. 2026 | Short-term trend stopped paying about 2009 in small-tick futures | ~100 futures, 1995-2025 | new, one group | abstract | a warning for 30 days |
| Zarattini et al. 2025; Bui & Nguyen 2026 | Crypto trend works | Sharpe above 1.5; 2.41 with a 12.7% fall over 3 years | authors' own back-tests, today's coins, tuned: **not independent** | extract; paper, parts | MINT's core |
| Cheah et al. 2022 | Trend among the best predictors of Bitcoin, also out of sample | none seen | peer-reviewed, one group | extract | MINT's core |

**Independently replicated or proven:** trend pays over long history; steadier size means fewer extreme days; the worst fall is set mainly by Sharpe ratio, volatility and time; constant put buying is expensive.
**Disputed:** volatility sizing as a source of extra return; stops; whether far-out puts pay for themselves.
**Attractive, mostly theory:** cushion rules, recovery rules, falling responses to strong trends, recent crypto results with Sharpe above 2.
**What the firms actually do**, as far as these sources show: many markets and speeds, steady volatility targets, a fall limit used as a check on lost skill. I found no replicated trick that keeps a single strategy's return and removes its falls.
