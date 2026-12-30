# ECON: who pays, in which condition (Bitcoin and gold)
Market data end 30 June 2025. Paper only. One author, no second reader.

**How far I read each source.** [R] = I opened the paper and read the parts used. [E] = search extract only (usually the abstract, reworded by the search tool). NBER, BIS, EconPapers, PMC and most publishers refused direct access. Check an [E] source before relying on its number.
**Own count** = `phases.py`, output in `phases.txt`. **Project** = our own records, quoted and not rerun. "My view" = reasoning without a source.
**Cut-off.** Some papers found by search are dated after June 2025 and use later data. I opened none of them. Three search summaries also showed later Bitcoin or gold news; none of it is used here. The gold and Bitcoin files were downloaded whole and cut at 30 June 2025 before any count.

## A. Bitcoin

Costs (the study's own setting, `spec.py`): .08% plus 2% of one day's swing for each unit traded.
Order size: a $10,000 account could not place about two thirds of MINT's Bitcoin orders if the smallest order is $100 (`institute/REPORT.md`; the minimum comes from search summaries).

| Mechanism | Condition where it should earn | Who pays, and why | $10,000 account? | Needed at the decision | If the condition is misread |
|---|---|---|---|---|---|
| **Trend, 20-40 days** | Long one-way moves | Late buyers and forced sellers; no proof who. No contract makes anyone pay | Yes. Spot or fund, few orders | Past prices | Repeated small losses in false starts |
| **Short trend** | Long, orderly falls | Leveraged buyers closing late | Partly. Needs a contract account and margin | Past prices, funding | Sharp rebounds; the loss has no natural end |
| **Breakouts** | First move out of a range that goes on | Same as trend: it is a trend rule | Yes | Past highs and lows | Buys the top of the range |
| **Mean reversion over days** | Overreaction without news | People who pay to trade at once; mostly in small coins | Hardly: many trades, small gain | Size of the move, cause of the move | Stands against a trend |
| **Buying dips in a rise** | Short falls inside a long rise | Nervous or stopped-out holders | Yes | Long average, size of the fall | Buys the first part of a crash |
| **Range trading** | Stable edges | People who chase the edge | Yes, but fees weigh | That the range will HOLD: not knowable | One breakout takes many small gains |
| **Recovery after a deep fall** | The low is in | Exhausted sellers, funds that must cut | Yes | That it is the low: not knowable | Buys a bear-market rally |
| **Crash orders** | Many coins fall together within minutes, then bounce | Closed-out leveraged traders. **Clearest payer in this table** | Yes. Small size helps; works on several coins | Only the price; orders rest in advance | No bounce: the loss comes together with the trend loss |
| **Funding pair** (own coins, short the contract) | Crowded, leveraged buyers | Leveraged buyers pay funding, **by contract** | Yes, but margin, exchange risk and tax | Current funding (visible), T-bill rate | Funding falls under the T-bill rate; exchange fails |
| **Cash interest** | Always; matters most when rates are high | The US Treasury | Yes | Today's rate | None in dollars; misses a rise |
| **Bursts after calm** | Calm, then a large move | Option sellers, if options are used. With price alone: nobody clear | Yes for price; options cost too much | Calm is visible; **direction is not** | Wrong side of the burst |
| **Abstaining** | No payer can be named | Saves costs and losses; earns interest | Yes | Honest doubt | Misses the few days that make the profit |

| Mechanism | Best outside evidence | What the project found |
|---|---|---|
| Trend | [Rozario and others](https://arxiv.org/pdf/2009.12155v1) [R]: Bitstamp 2011-2019, 255% a year walking forward, but **fees and slippage assumed negligible**, and yearly refitted settings gave "no predictable and attractive Sharpe ratios". [Cheah and others](https://eprints.soton.ac.uk/444582/) [E]: price trend beats other predictors out of sample; size not seen | Works. +4.36 points (2.86) at MINT level (`resolve153/teams/quant/REPORT.md`). Trades over 30 days earned 25.3 points a year, shorter ones lost 7.2 (`refine/REPORT.md`). The best five trades make 110% of the profit (`bottleneck/`) |
| Short trend | No Bitcoin-only study after costs found | Shorts lost on unseen data (REV-1, quoted in `engines/PREREG.md`) |
| Breakouts | No Bitcoin study I trust after costs. For futures see gold | The rule that sorts false breakouts measures the size of the day's move; even its best third loses (`resurrect/`) |
| Mean reversion | [Zaremba and others 2021](https://ideas.repec.org/a/eee/finana/v78y2021ics1057521921002349.html) [E]: over 3,600 coins; next-day reversal comes from illiquid coins, while the **largest coins show momentum** | Fast coin signals earn 4 to 10 times less than they cost (`grand2/`) |
| Dips | [AQR, "Hold the Dip"](https://www.aqr.com/-/media/AQR/Documents/Alternative-Thinking/AQR-Alternative-Thinking---Hold-the-Dip.pdf?sc_lang=en) [E]: US shares, 196 versions; average ratio .04 below holding, 8% with significant extra profit. The sample runs just past our cut-off | A lead on 11 funds (Holm .097 for the whole study); 40 coins: ratio .30, p .12 (`confidence/`). Shares: zero extra since 2018 (`resurrect/`). Own paper test runs |
| Range | None found after costs | Not tested alone; sideways markets hurt every trend form (`engineer/lab/REPORT.md`) |
| Recovery | [Daniel and Moskowitz](https://www.nber.org/papers/w20439) [E]: rebounds after big falls are where momentum loses most. That is a warning for shorts, not a buy rule | The 200-day rule halves size in a strong recovery (`academy/`). Removing it, or the brake, deepens falls (`playground/`) |
| Crash orders | [Nagel, "Evaporating Liquidity"](https://www.nber.org/papers/w17653) [E]: US shares; pay for supplying liquidity rises sharply with the fear index. No coin study found | +1.0 point (.2) in the registered test, on markets not used before; plan .5 to 1. **Every fill is simulated** (`grand2/`) |
| Funding pair | [He and others, 2022 version](https://arxiv.org/pdf/2212.06888v1) [R]: Bitcoin, high-cost case, 7.6% a year, ratio 1.79, active 20% of the time; gaps shrink over time. [BIS 1087](https://www.bis.org/publ/work1087.htm) [E]: carry above 10% a year on average, up to 60%; paid by small trend-chasers with leverage, while few can supply the other side | About .1 points in this account; rejected as extra profit (`refine/`, `engines/PREREG.md`). Can lose to tax in some countries (`fundamental/taxcost/`) |
| Bursts | [HAR models](https://eprints.nottingham.ac.uk/57681) and [a comparison](https://arxiv.org/pdf/2010.07402) [E]: Bitcoin's swing can be forecast; they disagree on the best model | A perfect swing forecast adds +.5 or -4.7 points depending on the case (`intel1/`): it does not give direction |
| Abstaining | See section 1 | Staying out before US releases cost 5.3 points in the Bitcoin book (`confidence/`) |

**Funding, own count** (Binance, before costs; T-bill rate in brackets, % a year): 2020 17.2 (.4), 2021 30.6 (.0), 2022 4.2 (2.0), 2023 7.9 (5.1), 2024 11.9 (5.0), first half of 2025 **4.4 (4.2)**. Under the study's own formula (`spec.py`: three quarters earns funding less .4%, one quarter earns bills), early 2025 pays about 4.1%, which is no more than T-bills.

## B. Gold

Costs (`spec.py`): .05% for each unit traded. Gold makes about one trend trade a year, so cost is not the problem. The number of trades is.

| Mechanism | Condition where it should earn | Who pays, and why | $10,000 account? | Needed at the decision | If the condition is misread |
|---|---|---|---|---|---|
| **Trend, 50/200 days** | Moves of years (2001-11, 2015-25) | Buyers with slow reasons (central banks, funds) move the price over months; the seller goes without. My view | Yes, one fund | Past prices | Late exit, late return; small cost each |
| **Short trend** | 1980-2001, 2011-15 | Holders who sell late | Contracts or inverse funds only | Past prices | Works against a buyer who ignores price |
| **Breakouts** | Same as trend | Same as trend | Yes | Past highs | False start |
| **Mean reversion over days** | Forced selling of gold for cash | Holders who need dollars | Yes, but the gain is tiny | Cause of the move | Stands against a trend |
| **Buying dips in a rise** | Falls inside a long rise | Same as above | Yes | Long average | 2011-13: each dip was the start of a fall |
| **Range trading** | Quiet years | People who chase the edge | Yes | That the range holds | One breakout takes the gains |
| **Recovery after a deep fall** | After a real low | Exhausted sellers | Yes | That the low is in | After 1980 the true low came 19 years later |
| **Crash orders** | A sudden gap with a bounce | Forced sellers. Rarer than in coins: dealers are deep, leverage lower. My view | A fund trades only in US hours; the contract is large | Price only | No bounce |
| **Futures carry / lease rate** | Lease rate above zero, or futures priced too high | The gold borrower pays the lender; futures buyers pay about the interest rate | **No** lending market for a small account. Buying the fund and selling futures returns about cash | Futures, spot, interest and lease rates | Little to win, margin calls to lose |
| **Cash interest** | High real rates, when gold has often been weak | The US Treasury | Yes | Today's rate | Misses a rise |
| **Bursts after calm** | Calm, then a shock | Option sellers, if options are used | Price yes; options cost too much | Calm visible, direction not | Wrong side |
| **Abstaining** | No payer can be named | Saves costs | Yes | Honest doubt | Gold rose while real rates were high (since 2022) |

| Mechanism | Best outside evidence | What the project found |
|---|---|---|
| Trend | [CFM, "Two centuries"](https://arxiv.org/pdf/1404.3274) [R]: a **basket** of commodity futures since 1960, ratio .8 for a 5-month trend, **before costs**; shorter trends have "significantly withered". **The basket has no gold in it** (oil, gas, corn, wheat, sugar, cattle, copper) | 5.4 points a year of the account; the selling signal **adds nothing over holding gold** (`refine/`). Gain at equal swing: 2.9 (2.6) (`engineer/core/REPORT.md`) |
| Short trend | None found for gold after costs | No short gold rule stands in the reports I searched |
| Breakouts and other chart rules | [Park and Irwin 2010](https://econpapers.repec.org/RePEc:wly:jfutmk:v:30:y:2010:i:7:p:633-659) [E]: 1985-2004, only 2 of 17 US futures markets keep a profit after correcting for the search. The extract does not say if gold is one | 0 of 16 chart patterns passed (`resurrect/`) |
| Reversion, dips, range | Nothing gold-only after costs found. [Erb and Harvey](https://www.nber.org/papers/w18706) [E]: a high **real** price was followed by weaker real returns, over years and not days | Single dips closed; fund dips are a lead (`confidence/`) |
| Recovery | None found | Not tested alone |
| Crash orders | Nagel (shares) only [E] | Tested on coins, not on gold |
| Carry / lease | [Barone-Adesi, Geman and Theal](https://ideas.repec.org/p/chf/rpseri/rp0907.html) [E], 1996-2009: the lease rate stands for gold's convenience yield and is lower when inventories are high. [Barro and Misra](https://www.nber.org/papers/w18759) [E]: real price +1.1% a year 1836-2011, swing 13.1% | "Gold premiums" is on the closed list (`grand2/BRIEF.md`). Contracts instead of the fund would cost .2 to .5 points a year (`institute/`) |
| Bursts | See section 1 | Perfect swing forecast: -.2 or +1.8 points (`intel1/`) |
| Abstaining | See section 1 | Staying out before releases: -2.1, almost all of it cost (`confidence/`) |

## 1. What can be seen in real time, and how late

| What | Seen in time? | Evidence |
|---|---|---|
| **Calm or stormy** | **Yes, within days to weeks.** Storms last | Own count, link of one month's swing with the next: Bitcoin since 2018 .33 (.10), since 2013 .45 (.08), gold fund .60 (.06). The same link for returns: .01, .11, -.06: none clear |
| **Up or down** | **Late.** Only after much of the move | See the delays below |
| **Sideways** | Only looking back. Nothing found says a range will hold | About half of all quarters go nowhere (section 2) |
| **Change of the average return** | Hardly | Project, `institute/learn_predict/REPORT.md`: a strategy that dies suddenly is seen after 43 to 67 months at strict alarms and 21 to 30 months at loose ones. No clever detector beat a plain fall or yearly rule |
| **Danger for momentum** | Partly: after a fall, with high swing | [Daniel and Moskowitz](https://www.nber.org/papers/w20439) [E]: crashes come in "panic" states and are partly forecastable; a changing size about doubled the ratio. Many shares long and short, not one asset |

**Delays, own count** (simple swing rule, best case with no fees):
- Bitcoin, turn of 50% (daily, 2010 to June 2025): middle 2.3 months, longest 11.4 (low of November 2022). When a low is confirmed the price has already doubled.
- Bitcoin, turn of 30% (weekly steps, 2013 on): middle 1.2 months, longest 9.4. Faster, but more turns to trade.
- Gold, turn of 20% (monthly averages, 1971 on): middle 8 months, longest 42 (low of December 2015).

- Project: even a perfect observer needs 5 to 23 days to be 75% sure that a Bitcoin rise is real, and most of the loss on a false start has happened by then (`playground/REPORT.md`, made-up markets).

**Published regime models:**
- [Shu, Yu and Mulvey](https://arxiv.org/pdf/2402.05272v1) [R]: US shares 1990-2023, .10% cost. A "jump" model had a ratio of .78, a hidden Markov model .51, holding .46. The Markov model switched 115 times, the jump model 14. The jump model **missed the 2022 fall** and was late at the ends of the 2000-02 and 2020 falls. The gain is mainly protection in long, stormy share falls. Bitcoin can also be stormy while it rises.
- [Kole and van Dijk](https://pure.eur.nl/en/publications/how-to-identify-and-forecast-bull-and-bear-markets/) [E]: US shares. Simple rules date the past best; Markov models forecast better because they use the **swing**.
- [Goulding, Harvey and Mazzoleni](https://scholars.duke.edu/publication/1586630) [E]: slow signals react late, fast ones give false alarms; a mix of speeds is the answer. Our own form of this failed: -1.67 (.17) (`institute/LEDGER.csv`).
- [Hidden states in Bitcoin](https://pdf.arxiv.org/pdf/2011.03741) [E]: the states are **not** lasting; they alternate often.
- [Christoffersen and Diebold](https://www.nber.org/papers/w10009) [E]: links between return, sign and swing. The swing can move the chance of an up day without giving a useful average return.
- [Cederburg and others](https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117) [E]: 103 share strategies. Sizing by swing does not reliably beat the plain form in real time. So a known swing is useful for **risk**, not proven for profit.

**Meaning for the selector (my view):** let it see swing, fall from the high, and trend at several speeds. Do not give it "sideways" or "recovery" as if known. Test it with the delays above, not with the generator's true phase.

## 2. Base rates (own count)

**Bitcoin**, [Coin Metrics daily price](https://github.com/coinmetrics/data), July 2010 to June 2025, turns of 50%: 9 finished rises, 9 finished falls.
- Falls: middle 5.4 months, .2 to 13.4 months, middle size -70%. Rises: middle 6.0 months, .3 to 35.1.
- Largest falls: 2011 -93%, 2013-15 -85%, 2017-18 -84%, 2021-22 -77%. So there are **four** big cycles, in a market that changed completely between them.
- Since 2013: 48% of days more than half under the high so far, 76% more than a fifth under it.
- Change over 12 months, since 2013: up over 30% in 66% of windows, down over 30% in 20%, between in 14%. Only 12 windows do not overlap.
- Quarters that go nowhere (net move under a quarter of the weekly path): 46% of 50.

**Gold**, [monthly averages](https://github.com/datasets/gold-prices), August 1971 to June 2025, turns of 20%: 8 finished rises, 8 finished falls. Monthly averages hide short falls. Not corrected for inflation.
- Rises: middle 28 months, 4 to 104. Falls: middle 20.5 months, 4 to 139.
- Long eras: up 1971-80; down or flat January 1980 to April 2001, 675 to 260 dollars (-61%); up to August 2011, 1,759; down to December 2015, 1,076 (-39%); up to June 2025, 3,353. That is **five** eras, two of them bad.
- The January 1980 price was passed again only in April 2007 (27 years), the 2011 high in July 2020 (9 years).
- 62% of months more than a fifth under the high, 35% more than two fifths under it.
- Change over 12 months: up over 10% in 41%, down over 10% in 16%, between in 43%. 53 windows do not overlap.
- Gold fund since November 2004: 48% of 79 quarters go nowhere.

**Warning:** any engine choosing between "bull" and "bear" learns from about four Bitcoin cycles or five gold eras. Days are not separate evidence. This is why learning on made-up and other markets is needed, and why it still proves little about these two.

## 3. What moves gold, and is it known before?

| Driver | Link | Known before the move? |
|---|---|---|
| **Real interest rates** | [Chicago Fed Letter 464, 2021](https://www.chicagofed.org/publications/chicago-fed-letter/2021/464) [E]: gold reacts to expected long-term real rates, inflation expectations and fear of bad times | **No.** The link is mostly same-day. Project: 22 clues linked .12 on the day, .02 the next day, .01 over five days (`bottleneck/`) |
| **Real rates since 2022** | Gold rose although real rates stayed high ([Janus Henderson](https://www.janushenderson.com/en-gb/investor/article/chart-to-watch-whats-behind-the-divergence-between-gold-and-real-treasury-yields/) [E], a fund seller, 2026) | A rule fitted before 2022 would have been wrong for years |
| **Dollar** | Moves against gold on the same day | No. A one-day lead we once saw was a date error (`bottleneck/`) |
| **Central-bank buying** | Same seller's note: about 1,000 tonnes a year 2022-24, about 500 before. [Arslanalp and others, IMF](https://ideas.repec.org/p/imf/imfwpa/2023-014.html) [E]: buyers are emerging markets; sanctions go with a higher gold share | Not in time. Figures come out later and may be incomplete (my view; delay not checked). It may explain why trends last, not when they start |
| **Time of day** | [Blose and others](https://ideas.repec.org/a/spr/jecfin/v42y2018i3d10.1007_s12197-017-9403-0.html) [E]: gains overnight, losses in US daytime; the authors say it survives costs | **The clock is known.** But it needs two trades a day: at .05% a side about 25% a year in costs (252 x .10%). Not for this account |
| **News and releases** | Prices react at once | No. Staying out cost money (`confidence/`) |
| **Any model** | [Hassani and others 2015](https://repository.up.ac.za/handle/2263/45362?show=full) [E]: 17 methods; none beat "no change" at 1 and 9 steps | No. Our filters for gold on real rates and dollar: inconclusive, smallest honest p .10 on other metals (`resolve153/teams/info/REPORT.md`). Gold miners: a small forecast lead, but trading it lost 3.1 points a year (`bottleneck/`) |

**Answer:** I found no driver that is both known beforehand and large enough to trade here. The past trend, the swing and the interest rate on cash are what an engine can honestly know.

## 4. Five common claims that do not survive
1. **"Detect the regime, then pick the right strategy."** The swing can be seen; direction is confirmed late, and sideways only afterwards. In our data an honest yearly choice lost 2.76 (.92), against -1.13 (2.29) for copies without skill (`resolve153/`).
2. **"Calm markets break out, so trade the breakout."** Calm tells little about direction. Chart rules kept a profit in 2 of 17 futures markets ([Park and Irwin](https://econpapers.repec.org/RePEc:wly:jfutmk:v:30:y:2010:i:7:p:633-659) [E]).
3. **"Always buy the dip."** On US shares the average version did worse than holding (AQR [E]). Our single-share version earned nothing extra since 2018. The up-trend form for funds is still open.
4. **"The funding pair is free money."** It is pay for exchange, margin and tax risk. The pay fell from 30.6% (2021) to 4.4% (early 2025), about the T-bill rate.
5. **"Gold follows real rates" / "Bitcoin follows a four-year cycle."** The first is mostly a same-day link and failed after 2022. The second rests on four cycles, too few to tell a pattern from chance.

## 5. What this means for the two engines (my view)
- **Bitcoin:** a trend core. Crash orders and T-bills are the only side incomes with a clear payer and low need for forecasts. Funding only when it is clearly above T-bills.
- **Gold:** near to "hold with a brake" plus T-bills. Expect a timing engine to protect in a 1980-2001 or 2011-15 market and to cost a little otherwise.
- **Keep shorts, range and burst specialists as tests, not as expected profit.** Nobody clear pays them.
- **The fair rival to a selector is a fixed mix,** because the information that would make a selector better mostly arrives late.
- Crash orders and the trend can lose on the same day. Count the money once.

## 6. Weak spots
1. Most outside evidence is [E]: I saw extracts, not the papers. Only four papers were opened: Rozario, He, CFM, Shu (in part).
2. No independent study after costs was found for Bitcoin shorts, Bitcoin or gold range trading, recovery buying, or gold trend alone. The best gold trend evidence is a basket without gold. Empty cells mean "not found", not "does not exist".
3. Base rates depend on the size of turn chosen and on very few cycles. No error range on them is honest.
4. Crash orders: the best payer, but no real fill and no coin study from outside.
5. `v3/DO_NOT_REPEAT.md`, named in the task, does not exist here; the lists in `grand2/BRIEF.md` and `grand3/BRIEF.md` were used instead.
