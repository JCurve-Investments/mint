# Devil's Advocate on P9, P5/P8 and P6 (Round III, 25 December 2026)
Paper only, data to 30 June 2025. Errors in brackets, clustered by day, by event or by half-year. Everything was rebuilt with my own code.

| Claim | Verdict | Claimed | My figure | Plan for MINT, points a year |
|---|---|---|---|---|
| **P9** thin coin pairs | Effect **stands smaller**; the income **falls** | +.65 (.24) a fill; 1.0% (.4) a month since 2023 | since 2023 +.19 (.25) a fill; .3% (.3) a month on waiting money, less than T-bills | **0** (at most .1 after a live record) |
| **P5, P8** coins below value | **Stands smaller**: the jump back is real, the risk is not in the numbers | +.72 (.08), +.83 (.11) | +.71 without one DAI event; **+.22 (.55) with UST put back** | **0** |
| **P6** cheap closed-end funds | **Stands**, as a choice among funds | +3.2 (.4) | +3.2 (.4); 2.0 to 2.5 with slow or dear trading | **0**; about 2 on money already in such funds |

## P9
**The engine is right.** On the raw bars I get the same 6,186 fills and +.68 (.22); the .03 is the minute in which the quote coin is converted. No exit price is missing. Prices are not bad prints: only 3% of fills had under $400 from sellers in the minute. Two price steps under the bid instead of one gives +.64. Silent pairs give almost no fills (7). Sold to real buyers, trade by trade, the exit is the same as in the bars.

**What breaks it**
1. **The "1.0% a month since 2023" contains two design months** (April 2023: 1.95; March 2024: 2.27). The four confirm months since 2023 give **.46 (.22)**. With five months nobody had opened (July 2023, January, June and December 2024, May 2025; chosen before I looked), nine months give .62 (.38).
2. **Size.** The rule takes half of all dollars traded in the minute, including those above our bid. With half of what was really sold *under* the bid (758 fills, trade by trade) .62 becomes **.27 (.33)**; one second late, .28 (.34). T-bills paid about .4 a month in these years. The good fills are the small ones: under $200 sold +1.6%, over $10,000 sold **-1.1%**.
3. **Time.** New months: +.31 (.25) a fill, p .11. All nine since 2023: +.19 (.25). September 2020 alone earned 20.6% a month on waiting money; from 2024 it is .56 (.58) even by the generous count. BUSD and TUSD pairs, which are gone, earned +1.13; the others +.45 (.28).
4. **Age of the price.** An order one minute older earns +.04 (.20) in the confirm months and -.35 (.26) since 2023. Two seconds late costs little.
5. **It loses when MINT needs the cash.** Since 2023: +.8 a fill on days with 5 to 19 fills, **-.6 on the nine days with 60 or more**. These are the crash-order days. If fair value fell over 4% in the minute, a fill loses 1.5% (63% of fills).
6. **Luck.** By month instead of by day p is .044, so .26 after Holm over 9. In the 4,658 fills since 2023 the best 5 days make 57% of the dollars. Without the best 1, 3, 5 days +.18, .14, .11 a fill; without the worst day +.44.
7. **Cost.** .3 is three fees with nothing for the spread. With .1 more: +.09 (.25) since 2023.

**Accounts** (10% waiting, one second late, half of the dollars under the bid, before interest lost of about .45): $10,000 with $20 a pair .8 points a year; $100,000 with $200 a pair .3. Net: +.3 and nothing.
**Survivorship is not the problem:** Binance's file list keeps dead coins, and pairs are chosen by the seven days before.

## P5 and P8
- **Events.** 438 fills are 77 episodes, but only **14 with three or more pairs**, on 13 days, and they hold 42% of the gain. Weighted by gain there are about 16 episodes. One (August 2020, two DAI pairs) holds 21%; there DAI stood above a dollar, so nothing was below value.
- **The error of .11 says nothing about risk.** 382 of 438 fills earn exactly +.61: the exit is fixed in advance, so every fill wins until a coin breaks. In 37% of fills under $1,000 traded in the minute.
- **The list was made knowing who survived.** The plan names UST and leaves it out. UST is a line beside the test, not a loss in it. renBTC is in only while Binance listed it.
- **Price of one broken coin.** UST under this very rule: -75% on Binance dollars, -94% on Coinbase and in BUSD. One such fill eats **91 good ones**. All three markets added: +.22 (.55). With a fifth of the ready money in it, one break costs 1.5 points, or 17 years of income at the pace since 2022 (.09 a year). One break in 17 years over all coins held is enough, and nobody can promise that.
- **Coins outside the list,** coarse daily bars: worst fill renBTC -87% (thin, after its issuer closed), USDN -26%, sUSD -13%, FEI -11%, USDK -8%. No daily history could be fetched for HUSD and HBTC.

## P6
- **Rebuilt exactly:** +3.20 (.39), since 2016 +3.08 (.62), with my own dividends 3.20.
- **Dating of asset values does not matter:** one session old 3.07, five old 2.65. No fund's value knows tomorrow's market.
- **Bounce.** The rule already waits one session. Two sessions 2.5, three 2.0, six 1.3 (.4), eleven .85 (.4). So over half is gone within a week, but not all. Two cents a side: 2.6. Days without trade: .15%. Funds over $500,000 a day: 2.9.
- **Survivors.** 50 of the 183 funds have no price at Yahoo. To cancel the effect, the 67 left out would have had to lose about 5.5 a year when cheap. Mergers and closings usually pay near asset value, which would help the rule. I could not measure it.
- **Asset value adds little:** the same rule on the fund's own price against its group earns 2.75 (.53). It is mostly a return of the fund's price to its group, not proof of the "outside value" principle.
- **Not an income.** Cheap funds less MUB, HYG and SPY one for one: +4.0 (1.5) since 2008, 2.5 (1.4) without 2009, 2.7 (1.8) since 2016, with a fall of 26%. MINT holds no such funds.

## Not tested
Place in the queue, refused or late cancels, order limits of the exchange, real fees at a small account, tax, funds that closed. My five new P9 months are now used. An order repriced within seconds (the team's lead) was not reviewed.
Files: `code/`, `out/`; bars in /home/user/w/data/r3/rev_principle (about 330 MB).
