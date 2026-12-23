# CLONE-5 pre-registration: five families of shadow clones (23 Dec 2026, before any clone is run)
AP's request of 23 Dec 2026, 11:56 UTC. Paper only; prices before 2025-07-01 only; no portfolio touched; MINT's trend rule with volatility sizing is the frozen benchmark.
## What counts as evidence
Bitcoin and gold history is used up for these questions (about 150 tests). So:
- **Simulated worlds answer:** would this clone find a real signal of a given size, and does it stay quiet when there is none? They can't show that a signal exists.
- **Real exam answers:** is it there? Judged on markets, news and option series no earlier study of the idea used: 25 more share funds (dips); news tone for Ethereum, oil, silver, copper, natural gas, shares and the euro (news, combined); option-implied volatility of oil, Nasdaq, Russell 2000 and emerging markets (volatility). For speed no unused market exists at one-minute detail, so the exam there is Bitcoin with one new split (moves with and without a headline), stated as reused history.
- Bitcoin and gold results are shown, marked "reused", and decide nothing.
## Simulated worlds (worlds5.py)
Six years of days per world: three market moods (rise, fall, sideways, about four months each), volatility that clusters, fat tails, sudden crashes. Years 1-2 are practice, years 3-6 are scored. Checked against Bitcoin's volatility, tails, clustering and trend-rule result.
| World | Truth inside |
|---|---|
| news real | five outlets of unequal quality carry a hidden signal that moves the next days (daily link 0.02 to 0.10) |
| news misleading | same, opposite sign |
| news priced in | news only repeats today's move |
| signals reinforce / contradict | six weak signals, all helpful / half harmful |
| volatility known | an option-like forecast sees tomorrow's volatility; direction random |
| dips rebound / dips continue | after a large 5-day fall in a rising market, five better / worse days |
| relation vanishes | the news or dip relation stops or flips at a random day in the scored years |
| nothing | no relation at all |
Speed worlds: events with a true jump, a share already done at detection, false alarms, and sources from 1 second to 137 minutes late.
**Seeds:** development 510001-510099 (rounds 1 and 2). Final 990001-990099, opened once, after the finalists are frozen in finalists.json. 600 worlds per type in development, 2,000 in the final.
## Clones, each with the weakness it targets
- **News:** N0 original (25% steps); N1 surprise only (part explained by past moves removed); N2 outlets weighted by past record; N3 slow build-up over 10 days; N4 waits for the price to agree; N5 trusts agreement, shrinks on conflict; N6 acts only when the past record is significant; N7 the same plus a stop when its last 90 days lost.
- **Combined:** C0 original ridge; C1 equal votes; C2 ridge pulled towards equal votes; C3 only signals with a significant record; C4 bet shrunk by the forecast's own uncertainty; C5 experts weighted by results; C6 may only cut.
- **Volatility:** V0 today's; V1 size by the option forecast; V2 the same, smoothed; V3 cut only when the forecast is far above the past; V4 average of both; V5 trend strength per unit of forecast risk.
- **Dips:** D0 original; D1 wait for the first up day; D2 leave on recovery; D3 leave after one more normal fall; D4 bigger for deeper falls; D5 trade only if its own last 20 dips paid; D6 only when volatility has jumped.
- **Speed:** S0 follow a price jump; S1 follow only jumps with news; S2 fade jumps without news; S3 halve a held position for 24 h after a jump against it; S4 S0 with a gate on its own record.
Round 2 may add at most three corrected clones per family, each naming the round-1 fault it fixes, tested on new development seeds.
## Measures
Gain against the benchmark at equal risk, points a year (dips: against cash, reward for risk). "Accepts" = t above 1.64 in a world's four scored years. Per clone: gain and acceptance in signal worlds, in the nothing world, and in the harmful worlds.
## Choosing finalists and passing
- One finalist per family: highest average gain over all its development worlds, minus twice the average loss in the harmful and nothing worlds.
- **Simulation pass** (final seeds): gain above 0 in signal worlds with acceptance at least 50%, loss in the nothing world under 0.5 points, loss in harmful worlds under 1 point.
- **Real pass:** equal-weight average over the exam markets, gain above 0, one-sided block-bootstrap p < 0.05 after Holm over the five families, both halves positive.
- Rescued = both passes. Promising = real raw p < 0.05 only. Otherwise not rescued. Only rescued parts are tried inside MINT.
Shown for every finalist: results in rising, falling, sideways, crash, calm, wild, false-breakout, announcement and thin-trading periods.

## Round 1 lessons and round 2 (written before round 2 ran)
Round 1 found one fault in the mathematics: the "significant record" test (N2, N6, N7, C3, C6) treated overlapping 5-day results too harshly, its t values spread 0.43 instead of 1, so gates almost never opened. Corrected clones and their reasons are in round2.json (13 clones; the most is 3 a family).
Dips gain a little even in the nothing world, because they are held in rising markets. Dips are therefore also shown against the nothing world.
## Finalists, frozen before the final worlds are opened
News N9, combined C5, volatility V5, dips D9, speed S6 (highest development score in round 2, as the rule says).
Real exam details, fixed here: trend rule for the exam markets = price above its level 30 days ago (Ethereum), 50-day above 200-day average (others); target volatility 40% (Ethereum) and 15% (others); cost 0.10% a trade side (Ethereum) and 0.05%. News: outlets are not separate in the broad news data, so N9 uses the tone alone; combined C5 uses tone, tone change, 7-day price move, volatility jump, share-market volatility index and the dollar. Volatility V5 uses OVX for oil, VXN for Nasdaq-100; GVZ (gold) is shown as reused. Russell 2000 and emerging-market indexes were not available, so silver, copper, natural gas, small shares and emerging markets are run with their own past volatility and shown as V8. Dips D9: 25 funds, next-open fills, 0.03% a side. Speed S6: Bitcoin one-minute moves above 5 usual sizes in 15 minutes and at least 0.3%, headline within the 30 minutes before or 5 after, Nov 2019 to Dec 2023.
## Amendment 1 (12:10 UTC, before any real exam ran; the final simulated results are known)
The broad news service (GDELT) stopped answering, so news tone for oil, silver, copper, gas, shares and the euro can't be fetched. The news exam uses headlines that name one coin (Ethereum, XRP, Solana, BNB, Cardano, Dogecoin, Litecoin, Chainlink) from the private archive, with each coin's own prices: a use no earlier study made. Good minus bad titles, exponentially averaged over about 3 days, titles up to 22:00 UTC, position from midnight. Archive Nov 2019 to Dec 2023; the first year is practice. These coins move together with Bitcoin, so this is less independent than eight separate markets.
Combined C5 exam: those eight coins (with tone) and oil, silver, copper, natural gas, platinum and corn (without). Signals: 7-day move, 90-day move, volatility jump, change in VIX, change in the dollar, tone.
## Amendment 2 (after the independent review; a correction of measurement, not a new choice)
The reviewer found that any clone whose multiplier changes also refreshes its bet size on that day, which the benchmark does not, and that this alone gains about 0.5 points a year in the simulated worlds. News and combined clones are therefore also compared with a clue-free twin that resizes on exactly the same days. Finalists stay as frozen.
The news source answers again, so the news exam first registered (oil, silver, copper, natural gas, shares, the euro) is run as well, with N9 unchanged, and reported beside the coin exam. Tone of day d is used from the close of the next session.
The combined average now gives each group (coins, commodities) its own weekly rhythm: weekend days no longer count coins alone at full weight.
Note: the news service refused again (429, then resets), so the exam on oil, metals, shares and the euro could not be run. real.py news2 is ready for it.
