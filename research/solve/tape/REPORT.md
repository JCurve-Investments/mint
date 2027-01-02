# TAPE: signed orders by size on Binance's whole record (2 January 2027)
Nothing from 1 July 2025 on was read. Errors in brackets.

**Answer: rejected. Large buyers less small buyers over a week gives -.048 (.043) with the next five days; plus .06 was needed. Wrong side; .06 is excluded (one-sided 95% upper bound +.023).** ETHUSDT was not opened, as sealed.

## What is new
Thirteen earlier families of order-flow tries (PLAN.md) used all sizes together, or, in who2, a thin Coinbase sample. Here: every trade, split by size of order. The prices had been seen.

## Data
- 52.3 GB zipped, 5.09 billion trades, 2.09 billion orders, 72 minutes, no sampling. Every file matched its checksum; bought volume agrees with Binance's own day files in two months checked.
- **No thin sampling:** odd and even hours agree .69 for large orders (who2: .36).
- **Zero fees:** the 257 days from 8 July 2022 to 21 March 2023 were taken out of everything by a rule set before the look. Wash trades in other years can't be told apart.
- Large = top 5% of orders (limit from .89 bitcoin in 2018 to .13 in 2025), 58 to 77% of volume. Small = lower 75%.

## The one look
| Link with the next 5 days | All | To 2021 | From 2022 |
|---|---|---|---|
| **Large less small** | **-.048 (.043)** | -.047 (.060) | -.027 (.077) |
| Large alone | -.034 (.043) | -.032 (.062) | -.001 (.070) |
| Small alone | +.033 (.051) | +.033 (.066) | +.021 (.080) |

p = .26; Holm with the 13 earlier families, 1.0. My own second program gives -.048 (.044). On the late part alone .06 is not excluded (bound +.10).

Shown: by number of orders -.066 (.046); no delay -.030 (.044); next day -.007 (.021); zero-fee days kept in -.052 (.042), alone -.216 (.094): 257 days, one of many lines, no finding.

**Money, MINT's Bitcoin half, gentle tilt (.15), equal swing:** -1.2 (2.2) points a year at 5 basis points a side, -1.3 at 10. 

**Breakouts (problem 4), 55 rises, 34 false:** loss from false rises 39% smaller, ten best kept 95%. But random sizes give 5% with a spread of 28, so this is 1.2 errors, and the result is .6 points a year lower. **Both amendments fail.**

## Why it fails
1. **Cause: the price has already moved.** Large buying goes with the same week's price (.49) and the same hour's (.48). It does go on: this week's large flow links .40 with next week's. But the next hour gives -.008 (.004) and the next five days nothing. What can be foreseen in the flow is already in the price.
2. **Deeper cause: the tape shows who was in a hurry, not who he is.** The side only tells who did not wait. The same owner can buy in a hurry here and sell patiently there. Evidence: Binance and Coinbase do not agree at all on weekly large orders (-.08) or small ones (-.05). That the owner is what is missing is my reading.

**The other side:** who2 and this test both lean minus. Together about -.043 (.027), 1.6 errors. Not predicted, so chosen after the look: not a lead.

## Can barrier 16 be signed off?
**Yes, as a limit for free data:** "None of the free records tested tells who trades in a way that helps with the next five days. Chain facts count traffic; the full tape shows haste, which the price already holds." Two different designs failed: deliveries on the chain, and order size (on a sampled and on a full tape). Not proven: that no smaller link exists, or that .06 is absent since 2022 alone.

**What would reopen it, exactly:**
1. **Named accounts** on a large venue, every trade dated, accounts sorted only by their past. Free records (Hyperliquid) start too late. At errors like these .06 needs about 26 years of one coin (8 chances in 10), so many separate markets are needed.
2. **Dated trades by type of investor** (fund, retail, miner), published within a day.
3. **Low value:** unread ETHUSDT could test the minus side under a new seal; a true -.043 would pass two errors about 1 time in 6.

## What went wrong
- The session stopped once while loading; no month was lost or doubled. 22 bad lines, one gap in the numbering.
- Only 2,277 days: a true .06 would have passed 1 time in 4. It is ruled out only because the result fell on the other side.
- Nobody else has rebuilt this.

**Proposed status: 16 Limit confirmed for free data (for the Devil's Advocate to sign); problems 1 and 4 unchanged.**
Series: tape_daily_BTCUSDT.csv.
