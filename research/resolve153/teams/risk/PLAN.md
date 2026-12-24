# Team risk: plan for 24 ideas, written 24 Dec 2026 before any outcome of this study was computed
Seen before writing: the 24 assignments, the old reports and code, both reviews, and the first and last dates of new downloads. No new result.
**Settings** are those of Project 226 (its functions in p226/teams/volopt/code are imported unchanged), so nothing is searched here. The whole of each new panel is therefore one frozen test (reserve), opened once. The new markets share calendar years with the old ones, so errors use blocks of dates over all markets together.
**Money on MINT's days.** The original use is reused from Project 226. Primary translation for all sizing ideas: T2, act only while the idea's own past record (known two days earlier) has t above 2 after two years. For books (options, fear index): T1, `res.judge` at 20% of risk.
**Risk check for every forecast and sizing idea.** Always-long book on each market, size = usual risk / forecast risk (cap 2), new forecast against (a) the old forecast and (b) a constant size, both with the same average holding, .05% a side; average of the worst 5% of months and worst fall, months redrawn in blocks of three over all markets together. The same two numbers for MINT itself against its same-average twin.
**Markets.** EV = 29 markets not used for release questions before (Project 226 used SPY, TLT, SLV, euro, yen, gold, Bitcoin): ZT ZF ZN ZB 6B 6A 6C 6S 6N 6M PL PA HG CL futures; DIA MDY IJR VNQ XLF XLU KRE XHB XLK; EURJPY NZDUSD USDCAD USDCHF USDNOK USDSEK. SH = the 261 US shares in the store (survivors; harmless for volatility, flattering for buying). CO = Binance coins with at least 1,000 days (dead ones included). OT = the "other" funds, indexes, futures and currencies.

| Idea | Question; who pays and why | Primary test (all new unless said) | Needed edge / class rule |
|---|---|---|---|
| MAG-EVENT | Are ranges on release days too narrow? Nobody pays; it is a risk forecast | EV, widened range against plain, range error on release days | 3 if p < .05 and most markets agree |
| S6-H5 | Does knowing a release is due improve tomorrow's forecast? | EV, all days, QLIKE, "release tomorrow" added | 3, same |
| MAG-POST | Do ranges stay wide for five days after? | EV, days 1 to 5 after a release | 3, or 4(c) if upper end at or below 0 |
| HYBD-TYPE | Is a size per release type better than one size? | EV, release days, type ratios against one ratio | 3, or 4(c) |
| V2-M | Does the size of the release-day move or its type improve the 5-day forecast? | EV, release days | 3, or 4(c) |
| ANT-AFTER | Does the surprise (two-year yield move, stand-in) raise the next five days? | EV, release days | 3, or 4(c) |
| VV-AVG | Average of four forecasts against the best past one | SH and CO, next day, QLIKE | 3, or 4(c) |
| VV-FULL | All inputs (fear index and change, own volume, share and dollar volatility, release tomorrow) against own prices | 60 shares (every fourth) and OT markets outside the old 23; crowding left out (no data for them) | 3, or 4(c) |
| VV-NEWS | News volume added to own prices | The daily count of US newspaper articles on policy uncertainty (FRED, 1985 on), one extra day late, on OT and 60 shares. Tone is not freely available: stand-in for volume only | 3; a failure stays 5 because of the stand-in |
| MI1-E-LEARN | Learned memory weights against weights frozen on the first 750 days | SH and CO | 3, or 4(c) |
| VV-FLOW | Funding, open interest, volume and taker share added, 5-day forecast | 21 other coins, Dec 2021 to June 2025 | 3, or 4(c) |
| MI1-E-REGIME | Half size in storms: less risk than a twin of equal average size? | SH and CO: worst fall, worst 5% of months, reward for risk | 3 needs both risk numbers better, p < .05 |
| MI1-E-CONF | Self-correcting error range against plain volatility sizing | SH and CO: same three numbers at equal average size | 3 or 4(c) |
| VO-EWMA | One-day options bought on the better forecast against the slow average. Payer: an option seller who prices too low | REAL traded one-day prices, Bitcoin and Ethereum (Project 226 used a formula price, Bitcoin only); difference per day between the gates; and each gate's own result. News counts left out (they removed nothing) | 4(a) if both gates lose surely |
| DEAR-OPTIONS | One-day covered sales. Payer: buyers of crash cover and lottery tickets | Cost: break-even against measured cost, by coin, by calm and stormy days (new measurement); premium elsewhere: 9-day and 1-day fear index against what followed (new) | 2 needs doubled cost not negative |
| VO-SELL | One-month sales unhedged. Payer: the same | S&P put-write index 1996 to 2025 and option-selling funds, results after REAL costs, share part removed with past beta | same |
| MI1-D4 | Gold volatility sales | GLDI, a listed note that sells monthly GLD calls at market prices, against GLD held at past beta, 2013 to 2025; silver, oil the same way. Break-even cost of the formula book | 4(b) if the upper end after costs is below 0 |
| MI1-D6 | Bundle of weak premia against its parts | Equal-risk bundle of trend (reused), gold premium (GLDI, real costs), Bitcoin covered sales at measured cost; and the bundle of all listed option-selling funds | 2 or 5 |
| VIX-ROLL | Short fear-index futures in calm curves. Payer: buyers of share crash cover | (i) SVXY, the listed short fund, real costs; (ii) 2006-07 to 2010-12 rebuilt from VIX and its 3-month index, the rebuild checked on 2011 on; share part removed. (ii) is new years | 4(b) or 5 |
| POKER-BTC | Does option skew and who is buying show a bluff? | (i) 21 coins: score = minus futures taker share, minus open-interest growth, link with next 5 days; (ii) S&P 500 with the CBOE skew index 1990 on (dear crash cover = bad) | needs link about .05 on one market |
| POKER-TRUE | The same clues at breakouts | the same two panels, on 5, 10 and 20-day breakouts, result after d/2 days | needs .05 |
| RISK-SPLIT | Weights by 1/volatility against half and half | Pairs of trend sleeves from different groups, none used in the old six-sleeve test: copper, platinum, gas, maize, soybeans, wheat, coffee, sugar, cotton, cattle, hogs, yen, pound, Australian, Canadian dollar, Nikkei, DAX, Hang Seng, Brazil, ETH, LTC, XRP, BNB, ADA | 4(c) if upper end at or below 0 |
| SWITCH | Weight 1 for a sleeve in trend, .5 if not | same pairs, weekly | same |
| TM-BANDIT | Weights follow the last 90 days (rate 10) | same pairs, daily; twin = same average weights | same |

Robustness only: doubled cost, one day late, two halves. Tail demanded for every option entry: worst month, worst fall, and a repeat of March 2020 (Bitcoin -50% in two days) and October 1987 (shares -20.5% in a day) at the chosen size.
Methods: First principles (payer), Byakugan (cost of trading in storms), Pokemon (many markets, states), Return by Death (are losses in one kind of day), Observation Haki (added inputs), Shikamaru (sizing against twins). No new made-up markets: Project 226's ceiling for volatility sizing (+.38) is reused.
Blocked by this session's network settings: SEC filing dates and Hugging Face file downloads (so no earnings dates of shares), the San Francisco Fed's news tone, Ken French's library.
## Amendments
