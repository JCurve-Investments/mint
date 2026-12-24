# Plan: operational and capital-protection stress tests (written 24 December 2026, before any loss was computed)
Paper only. No price after 30 June 2025 is used. No MINT rule is changed. Later events are described from the press only.
Words: **documented** = the size comes from a real event with a link (read as search extract, so "reported"); **own data** = measured in our price files; **assumed** = ours.

## 1. What each account holds and where (share of the account, average / highest day, 2020 to June 2025)
| Account | Crypto exchange | of which dollars in stablecoin | of which coins | Securities broker | of which fund Bitcoin | Futures broker | Net Bitcoin exposure |
|---|---|---|---|---|---|---|---|
| 1 Best MINT | 50 / 50 | 12.5 / 12.5 | 37.5 / 37.5 | 50 / 50 | 0 | 0 | 17 / 42 |
| 2 60% + crypto reserve | 52 / 70 | 13 / 24 | 40 / 59 | 48 / 70 | 0 | 0 | 9 / 25 |
| 3 60% + futures reserve, $250k | 30 / 30 | 7.5 | 22.5 | 58 / 70 | 10 / 23 | 12 / 31 | 9 / 25 |
| 3 at $10k and $50k | 30 / 30 | 7.5 | 22.5 | 70 / 70 | 0 | 0 | no contract fits, so the reserve is T-bills |
| 4 60% + fund reserve | 30 / 30 | 7.5 | 22.5 | 70 / 70 | see exposure.csv | 0 | 9 / 25 |
| 5 funds only | 0 | 0 | 0 | 100 | see exposure.csv | 0 | 10 / 25 |
| 6 60% + T-bills | 30 / 30 | 7.5 | 22.5 | 70 / 70 | 0 | 0 | 10 / 25 |

Full list in exposure.csv. Unrealised profit is settled into the margin every day in the tested rules, so at most one day of it is open; the crypto reserve is not reset daily, so its profit builds up until the 25% drift limit. MINT's pair: coins worth .75 of the Bitcoin half, contracts of (size held - .75), so usually net short, and .25 in stablecoin margin.
**Working assumptions.** Coins and margin sit at one exchange. The margin of each pair stands alone (coins do not back the contracts). A short is closed by the exchange when 1% of its value is left, and all its margin is then gone. Ether moves 1.2 times Bitcoin when a scenario names only Bitcoin.

## 2. Fault tree (top event: permanent loss over 5%, 10%, 25%)
Top event = ANY of:
1. **A keeper of the money fails** AND recovery is partial: exchange, securities broker, futures broker, fund custodian, stablecoin issuer.
2. **A hedge breaks** (ANY of: margin used up in a rise with collateral elsewhere; auto-deleveraging in a crash; margin rules tightened) AND price then moves against the leg that is left.
3. **Market gap** AND a long position is open.
4. **No orders possible** (feed stale OR venue down OR orders rejected) AND a long position is open AND price falls.
5. **Slow drain** (funding below zero, costs up) AND no exit.
6. **Chain**: 3 causes 2 and 4, which raise the chance of 1.
Single points of failure (one event is enough): exchange, stablecoin issuer, securities broker, fund custodian.

## 3. Scenarios, identical for all accounts and laid on every one of the 2,008 days from 2020 to June 2025
Reported: average day, 95% day, worst day. Recovery time = years to earn the loss back at the account's own past growth and at 14% a year.
| Id | Event | Size and duration | Word and source |
|---|---|---|---|
| A1 | Exchange fails, nothing returned | 0% | assumed |
| A2 | same, Mt. Gox | 17% of coins (142,000 of 850,000), first paid after 10 years | documented; the division is ours: [The Block](https://www.theblock.co/post/376205/mt-gox-postpones-repayment-deadline), [Cointelegraph](https://cointelegraph.com/news/mt-gox-pushes-repayments-to-2026-as-decade-long-saga-drags-on) |
| A3 | same, Celsius | 60.4% after 1.5 to 2.4 years | documented [FinanceFeeds](https://financefeeds.com/celsius-to-distribute-127-million-to-creditors-in-second-bankruptcy-payout/) |
| A4 | same, FTX small claims | about 119% of the dollar value of Nov 2022, paid after 2.3 years | documented [The Block](https://www.theblock.co/post/341633/ftx-begins-initial-fund-distributions-to-customers-as-its-bankruptcy-recovery-forges-on) |
| A5 | Exchange robbed but pays (Bybit, Feb 2025, $1.5bn) | no loss, 3 days | documented [CNBC](https://www.nbcsandiego.com/news/business/money-report/crypto-exchange-bybit-says-it-fully-replenished-reserves-after-record-1-5-billion-hack/3762071/) |
| B1 | Securities broker fails, all returned (Lehman) | funds frozen 14 days (duration assumed) | documented [SIPC](https://www.sipc.org/news-and-media/news-releases/20121005) |
| B2 | same, 5% missing | | assumed |
| B3 | Futures broker fails (Peregrine) | 37% back after two years | documented [farmdoc](https://farmdocdaily.illinois.edu/2014/07/peregrine-financial-group-two-years-and-counting.html) |
| B4 | Futures broker fails (MF Global) | 100% back after 2.4 years | documented [SIPC](https://www.sipc.org/news-and-media/news-releases/20140403). Refco 2005: accounts sold to Man; the unregulated arm's customers were offered 23 to 65 cents [Royal Gazette](https://www.royalgazette.com/?p=111416) |
| C1, C2 | Fund custodian loses 20% / 100% of the coins | | assumed; over 80% of US funds share one custodian, whose insurance is shared [Cryptobriefing](https://cryptobriefing.com/coinbase-dominates-spot-etf-custody/) |
| D1 | Shorts pay 17% a year for 4 weeks | worst 28 days, Mar-Apr 2020 | own data |
| D2 | Shorts pay 52% a year for 4 weeks | worst single week (Mar 2020) four times over | assumed |
| E1, E2 | Margin demands x2, x3 | futures broker 40% to 80%, 120%; exchange 10% to 20%, 30% | assumed; real steps were CME Bitcoin 35 to 47% [Bloomberg](https://www.bloomberg.com/news/articles/2017-12-12/higher-margins-set-for-cme-s-soon-to-launch-bitcoin-futures), gold +19% in April 2013 [report](https://www.coastaldigest.com/news/52719-gold-prices-drop-9-biggest-one-day-fall-in-30-years) |
| F1-F3 | Gap of -20, -30, -50% in Bitcoin | no chance to act | assumed; the worst real 24 hours are measured in our data |
| F4, F5 | Gap of +20, +30% | | assumed |
| F6 | Gold -10% in a day | -9% on 15 April 2013 | documented, rounded up (same report). On 24 March 2020 futures stood $70 above spot [Yahoo](https://uk.finance.yahoo.com/news/london-spot-gold-falls-65-132319536.html) |
| G1-G3 | Liquidity gone: Bitcoin falls 10% a day, exit after 1, 2, 3 days at 10 times the cost | | assumed |
| H1, H2 | 5% / 20% of orders fail at random, tried again a day later | replay 2015 to June 2025 | assumed |
| H3 | One exit missed for a day / a week, at the worst moment | replay | own data |
| I1-I3 | No fresh data or no orders for 1, 3, 7 days | positions frozen, real prices | own data; Binance and Coinbase down on 19 May 2021 [Fortune](https://fortune.com/2021/05/19/coinbase-binance-outage-crypto-bitcoin-crash/), BitMEX 25 minutes on 13 March 2020 [BitMEX](https://blog.bitmex.com/site_announcement/ddos-attack-13-march-2020), CME over 10 hours on 28 Nov 2025 [Insurance Journal](https://www.insurancejournal.com/news/midwest/2025/12/01/849319.htm), New York closed 4 trading days in Sept 2001 [Fox](https://www.foxbusiness.com/markets/nyse-closings-are-rare-a-historic-look-back) |
| J1 | Collateral transfer late: +40% in a day, the short is closed, price returns to the start | | assumed |
| J2 | same, price stays | | assumed |
| K1 | Auto-deleveraging: Bitcoin -30%, shorts closed at -20% | 10% of fall unhedged | mechanism documented, 10 Oct 2025 [CoinMarketCap/BitMEX](https://coinmarketcap.com/academy/article/october-crypto-crash-left-market-makers-holding-coins-bitmex-reports); size assumed |
| L1 | Stablecoin at .88 | | documented, USDC 11 March 2023 [Reuters](https://www.kitco.com/news/off-the-wire/2023-03-11/update-3-circle-assures-market-after-stablecoin-usdc-breaks-dollar-peg); dollar rails for exchanges closed the same month [Yahoo](https://finance.yahoo.com/news/silvergate-closes-sen-platform-institutions-234111679.html) |
| L2 | Stablecoin at .07 | | documented, TerraUSD May 2022 [Fortune](https://fortune.com/crypto/2022/06/29/crypto-winter-crash-nansen-three-arrows-capital-celsius-ether-staked-depeg) |
| M1 | All at once: Bitcoin -20%, gold -10%, D2 funding, 2% loss on each open reserve pair | | assumed |
| N1 | Chain: K1, then three days without orders and -20% more, gold -5%, then A2 | | assumed |
Not modelled: staked ether (no account holds any; its 2022 discount was about 5%), tax, theft from the owner.

## 4. Failure chances
Never one figure. Exchange failure .25, .5, 1, 2, 4% a year. (Of 80 early exchanges 38 closed within about five years, [paper](https://jszurdi.github.io/content/academicpapers/toit18.pdf); today's large ones are surely safer, how much is unknown.)
Ten-year clones use for all other events, per year, all assumed: securities broker 14-day freeze .2%, 5% missing .05%, futures broker .2% (half B3, half B4), custodian 20% loss .1%, total loss .02%, stablecoin .88 2%, .07 .1%, auto-deleveraging 5%, outage 1 / 3 / 7 days 200% / 30% / 5%, margin x3 10%, funding D1 10%, D2 3%, collateral late J1 2%, gap -30% beyond history 2%, liquidity G2 5%, missed exit 20%. Exchange failure recovery is drawn equally from A1 to A4. Half and double all of these are also run. Clones: 91-day blocks from 2020 to June 2025, 10 years, same luck for all accounts; events are five times as likely in the 14 days after a Bitcoin day of -10% or worse, total rate unchanged. A second run lowers growth so that Best MINT earns 14%.

## 5. Remedies (eight, each tested on Best MINT and on account 2)
1 two exchanges; 2 only margin at the exchange, coins elsewhere, daily sweep; 3 funds only; 4 no hedged pair; 5 resting stop orders 10, 15, 20, 25% below the last decision price (hourly lows, .5% slip); 6 halve when data are 24 hours old; 7 double margin at the exchange; 8 size in proportion to the room left before a 15% loss limit.
For each: loss avoided per scenario, cost in points a year, new risk. A remedy **fails** if it costs more than the expected loss it removes at 1% exchange failure, or adds a worse worst case. A failed one is traced and repaired once. **Dominates** = no worse on expected loss, worst case and cost, better on one. One-day exit rehearsals cannot be tested on data; only their cost is worked out.

## 6. Checks of the program
Planted cases with answers known by hand: perfect hedge moves nothing; liquidation at the hand-computed price; all money at a failed exchange lost; stablecoin break on a full hedge equals the whole pair; frozen for zero days changes nothing; zero failure rate gives clones equal to plain bootstrap; one sure failure gives the analytic loss; missed-order rate 0 gives the tested series.
