# Funding without an exchange, and the price of a small fall (2 January 2027)
Paper only, nothing after June 2025 read. Errors in brackets. Points = per cent a year. All years seen before: "promising" is the ceiling.

## Answer
| Barrier | Result | Status I propose |
|---|---|---|
| 14 Funding is not free income | **+.32 (.11) points on a $10,000 account** since 2022, no money at any exchange. Planned +.21. The mark is .5 | Partial mark met on past data: **promising** |
| 15 30% with a 1% fall | Simulated: at a 5% typical fall the plan rises by .2 to .5 from funding, .8 with crash orders. 8% is not reached | **Not solved** |

## Part 1. Who is paid for what?
Pay above T-bills for lending against Bitcoin, points a year:
| | 2020 to June 2025 | Since 2022 |
|---|---|---|
| Exchange failure and hurry (perpetual less CME future) | 6.8 | 2.0 |
| Tied-up money (CME when Bitcoin is flat) | 2.2 (1.3) | .3 (1.4) |
| Demand for leverage (CME when Bitcoin rises) | 1.8 | 1.1 |

The exchange part since 2022 is about what a 1.9% yearly failure chance costs, so it is fair pay, not a gift. What can be earned safely is demand for leverage, which comes in rises.

### Designs
| Design | On the account since 2022 | Double cost | Verdict |
|---|---|---|---|
| **1. Half spot fund, half short fund (BITI), 40% of the account**, in above 10% basis, out below T-bills | **+.32 (.11)**; since 2023 +.46 (.15) | +.23 | **Promising**; Holm p about .04 over 7 tests |
| The same on all idle money, MINT at 60% / 38% size | +.34 (.15) / +.49 (.19) | +.11 / +.27 | Promising, but up to 37% in one short fund |
| 2. Two thirds spot, one third -2x fund (SBIT), beside full MINT | -.22 (.18) | -.49 | **Rejected** |
| Margin only, three exchanges, daily sweep | +.30 (.17), transfer fees left out | +.23 | Rejected: one exchange could take 2.6% |
| 3. Margin only, four exchanges, hourly sweep, plus design 1, MINT at 60% | -.19 (.23); at $50,000 +.32 (.21) | -1.09 | **Rejected at $10,000** |
| Cheapest form for MINT's own Bitcoin | -.08 (.07) | | Rejected |

- **Why $10,000 works:** proportional costs. The pair needs about 27 corrections a year. At $1 an order they cost 1.3 points on a $4,000 sleeve; with a broker that charges nothing, .2. I did not verify any broker's terms.
- On 200 shifted dates the rule never did as well. Monthly link with MINT .05, since 2022 .21; worst month -.16.
- **2025 was negative** (-.06); the rule was in on 45% of sessions to June. Beside full-size MINT too little money is idle: +.05 (.08).
- **Why -2x funds fail:** SBIT earned 10 (5.5) points a year less than its model, in nearly every month; the ether twin ETHD 6.5 (8.3) less. They seem not to pass on the futures premium; I could not see their holdings.
- **How much is at risk with "only the margin" at an exchange?** More: gains pile up in a crash, and the coins are left bare. Four shorts of 4%: 1.7% at worst if the short is replaced within an hour, **2.7% if bare for a day** (March 2020). Hourly sweeps need 47 moves a year per exchange, about .9 point at $10,000 if each costs $.50. One forced closing occurred; its cost is not included.

### Places never read before
| Place | On the pair's own money | |
|---|---|---|
| Canada, BTCC + BITI.TO, April 2021 on | +1.03 (.89) | cannot tell |
| Hong Kong, 3042 + 7376, one year | -.27 (2.08) | cannot tell |
| Ether, ETHA + ETHD, one year | +.04 (1.66) | cannot tell |
| Ether, -1x, part model, since 2022 (shown only) | +.90 (.31) | link .60 with the Bitcoin pair |

### Who can still fail
No exchange holds anything. But 20% of the account is coins with a keeper and 20% is one short fund. Three spot funds cut the first to 7% each at the same income. I found no second US short fund to split the other. **If the owner counts funds as companies, the 2% limit is not met.**

### Limit
Half the money works, 53% of the days, at 5.8 points above T-bills, less .7 drag: .80 on the sleeve. The full mark needs 1.25, so about 7.5 points above T-bills, or a form in which 70% or more of the money works. I found none with a record. What would reopen it:
1. CME's spot-quoted .01 Bitcoin contract (began 30 June 2025, no rolls). My model gives only +.25, so it is no cure by itself.
2. A listed basis fund (one, NBIT, was filed in September 2025; launch not confirmed).
3. Real fills in BITI at 16:00.

## Part 2. What does a small fall cost?
Best planned return by typical ten-year fall, payer team's world (harsher than the old one):
| MINT worth 14% / 10% | 1% | 2% | 3% | 5% | 7.5% | 10% |
|---|---|---|---|---|---|---|
| MINT + T-bills | 4.9 / 4.6 | 5.3 / 4.8 | 5.7 / 5.0 | **6.4 / 5.4** | 7.1 / 5.8 | 7.9 / 6.2 |
| + funding | 5.3 / 5.0 | 5.8 / 5.3 | 6.3 / 5.5 | 6.9 / 6.0 | 7.6 / 6.3 | 8.3 / 6.7 |
| + crash orders | 5.4 / 5.1 | 5.8 / 5.4 | 6.2 / 5.6 | **7.1 / 6.2** | 8.0 / 6.6 | 8.7 / 7.0 |
| Disaster-bond mix D3b alone (2.0 points) | 4.6 / - | 5.3 / 4.6 | 5.7 / 5.0 | 6.4 / 5.5 | 7.2 / 6.0 | 7.9 / 6.4 |

- In the older frontier world MINT + T-bills gives 7.8 / 6.2 at a 5% fall.
- **Funding here means all idle money, about 80% of the account, in two kinds of funds.** With the 40% sleeve it adds about .2, not .5. So the +.5 step is met only in simulation and only with that concentration.
- Crash orders keep 10% at three exchanges: 3.3% lost if one fails, which breaks barrier 14's limit.
- Disaster bonds add nothing at small falls, alone or on top.
- **30% a year with a 1% fall: the plan is 5.4.**

### Giving up something else
At a 5% typical fall, change against MINT + T-bills (older world), 14% / 10% plan:
| Road | Change | What is given up |
|---|---|---|
| Calls instead of coins | -1.2 / -.4 | average |
| Call spread | -.7 / +.1; options 10% dearer -2.1 / -1.1 | best trades |
| Coins with a sold call | -.4 / -.2 | best trades |
| Only the year's gains and interest at risk | -.2 / -.1 | average; fewer losing years (3.7 against 6.6%) |
| Stake locked for ten years | -.6 / -.3 | 1-in-20 fall 8.4 against 7.3 |
| **Size shrinks toward a floor under the peak** | +.1 / +.1; payer world **+.5 / +.4** | about 1 more losing year in 100 |

- Option costs: 186 days of real Deribit trades, November 2024 to June 2025. A 30-day call cost 1.05 times recent movement and 1.2 times what followed.
- The last road, my third design, missed its sealed mark (.5 in both worlds at both plans). On MINT's real days in order, pay cut to plan, it gave -.13 to +.07. It does cut the 1-in-20 fall from 8.7 to 6.7 (payer world).
- With funding and crash orders: 7.7 / 6.5 at a 5% fall.

**Limit:** moving risk in time or selling the upside buys almost nothing. Only separate income lifts the line.

## Faults
- First run of the option roads used the wrong day's move; void, mended, noted in PLAN.md.
- Design 1 is known from grand2; new are the proportional costs, a rebuild from fresh downloads, and the tests around it.
- Design 3, the last road and its checks were written after earlier results.

Files: daily_pair.csv (columns T1_0.4, BITI_0.6, BITI_0.38), daily_ether.csv, daily_Canada.csv; solve/frontier holds the part 2 programs and tables.
