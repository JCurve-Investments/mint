# What information does MINT lack? (24 December 2026)
Paper only, data to June 2025. Errors in brackets. "Points" are points a year beside best MINT at equal risk. All 42 sources with evidence are in `sources.csv` (12 tested earlier, 30 further), all numbers in `results.json`.
## Answer
**I found no free, early source that is not already in the price.** Three new sources were tested on markets or years MINT had not used for the question, and none earned money after costs. One, the Treasury auction calendar, shows a real price effect that is about as large as the cost of trading it.
## Who pays, and for what
| Kind | Evidence in MINT | Verdict |
|---|---|---|
| Early: knowing first | Release surprises (11,700 cases), headlines, networks, page views and crowd odds: links about 0 a day later | Free public data is priced by the time we can trade. More sources of this kind are not worth a search |
| Pay for risk or for lending money | Funding paid by borrowers (in MINT), trend, option selling, the night before the Fed | The only kind that clearly earns, and MINT already owns the best of it. Pay can vanish: Fed weeks had Sharpe .67 to 2016 and -.76 since |
| Slow constraint: someone must trade | Month end, trend funds, Treasury auctions | Real before costs, but the profit is about the size of the trading cost. Value depends on cheap execution, not on more information |

So the other two kinds are where the value is, but what is left there is small. This is a judgement across studies, not a test of its own.
## Tests
| Test | Sharpe after costs | One-sided p | Doubled costs | Beside MINT, points |
|---|---|---|---|---|
| C1 short Treasuries 5 sessions before 10- and 30-year auctions, long 5 after; 2009-25 | +.10 (.21) | .32 | -.34 | -0.58 (.81), range -1.89 to +.72 |
| C2 short coins aged 30 to 365 days, long older ones; 504 contracts, 2021-25 | +.09 (.55) | .43 | .00 | +0.85 (1.16), range -1.06 to +2.71 |
| C3 shares in even weeks of the Fed calendar; 2017-25 | -.76 (.36) | .98 | -.92 | -1.83 (.83), range -3.19 to -.42 |

- **C1: no gain shown.** Before costs the Sharpe is .53, and the rule beat 99% of 300 false calendars. The 30-year fund fell .39% (.14) before auctions, but the rebound was only .10% (.14). The rule breaks even at .061% a side and we charge .05%. At .02%, which bond futures may allow, Sharpe would be .36, worth about half a point at best. The 30-year part alone made .38 (.23), chosen after looking.
- **C2: no gain shown.** The well-known fall is real: of 102 coins followed from day 30 to day 365, 85% trailed Bitcoin and the middle one lost 49% (middle older coin: -27%). But the average new coin lost only 8%, because a few multiply, and a short seller pays for those. Matching risk gives +.39 (.52); the 30-180 day version loses. Four and a half years cannot settle it.
- **C3: ruled out in the registered direction.** The rule works on the paper's own years, so the code finds the effect where it existed. Twelve foreign indexes agree that it is gone (-.74, error .37).
## Controls
| Planted Sharpe after costs | C1 found | C2 found | C3 found |
|---|---|---|---|
| none | 0% | 3% | 0% |
| .5 (worth about +1 point) | 61% | 25% | 38% |
| 1.0 (about +3.8 points) | 99% | 67% | 99% |

An edge worth 4 points would have been seen in C1 and C3. An edge worth 1 point could be missed in all three.
## Side looks (exploratory)
- Dealers left with more bonds than usual, then a rebound: link .066 (.034) over 5 sessions, 770 auctions. It needs .026 to .058 to pay. All of it comes from the second half (.114 against .014), so it is not a lead.
- Bitcoin on auction dates: +.61 (.29), the best of the side looks. It fails two checks: starting 10 sessions earlier gives -.19, and the profitable half is simply Bitcoin's own rise (better than only 69% of random windows).
- Wide credit spreads: no link with the next quarter of US shares (-.01, error .09) in 39 years. That is the price of slow clues: even 39 years give a blurred answer.
- Gold on auction dates -.21 (.30); 5- and 7-year auctions -.23 (.24) after costs, +.68 before.
## Shortlist, best first
1. **Cheaper execution of known scheduled trades** (30-year auctions, month end). Not new information; it needs real futures costs.
2. **Token unlock dates as first published.** The only uncollected source with many separate events.
3. **Dealer share at auctions.** Free, exact, public at 1 p.m.; watch only.
4. **Dealer positions and fails; repo stress.** Sensible economics, too few events.
5. **Gold tonnage, Shanghai gap, warehouse stocks.** Slow or late, and close to what the India and China premiums already showed.
## Worth collecting from now on?
Years needed for an 80% chance of proof: daily clue with link .10, 2.5; daily .05, 10; weekly .10, 12; monthly .25, 8; a book of Sharpe .5, 25; of Sharpe 1.0, 6.
| Source | Effort | Answer |
|---|---|---|
| Unlock calendar, saved weekly so later edits show | About a day to set up, if a free source allows it | 1.5 to 3 years (assumes 230 unlocks a year, a 2% effect and 15% noise; my guesses) |
| Real costs of bond futures and Bitcoin orders | Small; the order test already runs | Months |
| Gold tonnage, Shanghai gap, warehouse stocks, fund flows | Days each | About 12 years at link .10. Not worth it |
| Refunding statements, wallets, margin and legal notices | By hand | Never at 4 to 10 events a year |

No collector was started.
## Faults and limits
- Treasury's own site is refused here. The auction table is a public copy on Hugging Face; its 2024 dates fit the known schedule, but I did not compare it with the original. Later rows were dropped while streaming and never saved.
- A web search returned 2025-26 results for new coins that I had not asked for. This is noted in PLAN.md; the rule's direction was already known from older reports.
- One request for the list of dollar coins returned present-day supply. It was not read or used.
- Coins count from their first month on Binance, not from their creation, so some "new" coins are old. About 70 contracts stopped trading before June 2025 and are included; after that their position is held flat until the weekly reset.
- False calendars show what luck gives on the same prices; they do not cover new kinds of markets.
- Statements marked "general knowledge" in `sources.csv` were not checked. Nobody has reproduced these numbers yet.
