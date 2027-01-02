# Many markets as one judge. Plan, 2 January 2027, before any reward was computed
Paper only. Nothing dated 1 July 2025 or later is read. Seen before writing: old reports, market names, dates, counts of markets by year, and made-up rewards (power.py). "Reward" = return per unit of yearly swing. Points = % a year at a 10% swing.

## What earlier tests did, and what is new
| Question | Done before | New here |
|---|---|---|
| Common trend health | next1/practical (418 Yahoo markets, two years -> next year, 1988 on: slope -.22 (.24)); six/c2/learn (one market against others; yearly mean no memory -.02, -.21 (.16)); institute/learn_predict (427 markets as witnesses for a dead E1: no help); barrier/arch b and f (common part inside two learners, no gain); crowding (quarter, 1988 on); devil rerun (.92 to 2008, .18 since) | **All read 1985 on.** I build a record from the 1840s: 119 monthly series, NBER and US price agency raw materials (wheat, copper, hogs, wool ... 25 to 30 alive 1900-1940), shares, bonds, currencies. 1860s to 1984 was never read for this. Target a quarter |
| MINT's own parts | preserve/transfer2 (419 markets: gentler start -.004 (.006) Sharpe after costs, -.020 (.005) before; against the same book without it); fusion matrix (MINT and made-up markets); refine/decide (switch-off on MINT; brake on unused markets); six/start (another slow start) | Judged against **random sizes with the same average and spread**, all six parts at once, mended futures and currency returns, 300 or so coins, errors from half-years common to all markets |
| Reopened ideas | see section 3 | panel instead of MINT's own past or made-up markets |

## 1. Common trend health (main test H1)
- **Reward of one market in month t:** position = average over 3, 6, 12 months of (move / own past swing), each cut at -1 to 1; long or short, so a market's plain rise is not counted. Prices are monthly averages, so the position uses prices to the end of month t-2: one month is skipped. Divided by own past swing. Years with fixed or posted prices (fewer than 9 changes in 12 months) are out. Moves over 60% (bonds 30%) in a month count as no move (unit slips, closed exchanges). German prices August 1914 to May 1924 are out. Spot prices: no storage, no interest, no costs. It is a thermometer, not an income.
- **Pool:** mean in each group (at least 3 markets), groups equal, brought to one swing by its own past. Known at month end.
- **Test:** link of the pool's mean over the last 36 months with its sum over the next 3 months, quarters not overlapping. One window only, nothing chosen. **Exam = all quarters to December 1984, opened once.** 1985 on is shown beside it; it has been read before. This turns the usual order round because the early years are the unread ones and there is nothing to choose.
- Error and p: 5,000 shuffles of whole years of the pool (this holds the small downward bias). Expected sign plus. Target 12 months is a side reading.
- **Learner L:** belief = (4 x .5 + sum of last 36 monthly rewards) / 7 years; size = belief / .5, cut at 0 to 2. Against its frozen twin (size 1) at equal swing on the pool itself; then on MINT's gold half (2006 on) and Bitcoin half (October 2015 on), seen years. Needs +.5 point and two errors.
- **Power (made-up):** 110 years, error of the link .048. A lasting spread of the yearly reward of .6 is found in 83%, .4 in 48%, .25 in 20% of tries. 1985 on: 40, 23, 11%. **Even when health truly changes with a spread of .4, the learner gains nothing (0.0); at .6 it gains .6 to .7 with an error of .3.** So the learner can only win if changes are large.
- **Barrier 13:** how much of the lasting difference in reward is common to all markets, and how long the pool needs to notice a death (description).

## 2. MINT's parts against random sizes (six main tests)
- **Markets:** Yahoo panel without gold, GLD, VIX, IRX; coins without Bitcoin, stable, gold and leveraged tokens (at least 500 days, as barrier/arch). Futures: returns are already above T-bills. Currencies: interest earned and paid; pairs without a rate left out. Shares and funds less T-bills. Index levels: 2.5% a year of dividends added. Costs a side: .05%, bond and currency futures and pairs .02%, coins .10%; doubled beside. Daily moves cut at 8 own swings. Front-month jumps stay in (known fault), shares are survivors.
- **E1 on daily closes:** Bitcoin form (20 to 40 calendar days, gentler start, size by swing, 200-day halving, 15% brake, .20 band); planned swing = .7 of the market's own past median swing. Gold form: 50 over 200 days, size by swing, brake.
- **Part = E1 with it / E1 without it**, a multiplier while in the market. Random twin: the same multipliers, moved along the market's own days in position by a random share (100 draws, the same share in all markets), so average, spread and stickiness are equal. **Main number: reward with the part less mean reward of random twins, before costs, x 10 points.** Beside it: with less without, after costs and doubled costs.
- Parts: P1 gentler start; P2 size by swing (against one constant size); P3 200-day halving; P4 brake; P5 the trend itself, in or out (against holding, with its in-and-out days moved); P6 the same for gold's form.
- Average: shares, funds and indexes, futures and currencies, coins count a quarter each. Error: half-years common to everything. Halves (to 2012, 2013 on) and coins alone shown.
- **Words:** skill = above 0 after Holm; harm = below 0 after Holm; otherwise no skill shown. Mark of problem 4 for P1: loss of false rises (spells that lose without the part) a tenth smaller at equal swing, 90% of the ten best spells kept, and better than random twins by two errors.
- Power: about 40 half-years; error expected .1 to .2 point, so .3 to .6 is visible.

## 3. Four reopened ideas (four main tests)
| | Idea and why it may work | Why it could not be told | 
|---|---|---|
| S1 | size by the larger of the 20-day and 365-day swing. Swings return to their usual level, so size is largest just before storms | preserve B1, engines: Bitcoin -1.2 to -2.4 (1.4), gold +.2 (.4), rest made-up |
| S2 | the brake looks at the last year's high only. A high of three years ago says nothing about today | preserve R1: +.7/+.9 (.5) on MINT, refused on made-up sideways markets |
| S3 | gold's form as the mean of five pairs (35/140 to 70/280). No forecast needed: one pair is a guess | fusion C1: gold only and made-up markets. Five lengths helped Bitcoin's form on other markets (+.36 (.08)) |
| S4 | half size for a whole spell when the spell before lasted 20 days or less and lost. Range markets stay range markets | preserve L2a, playground F2: seen on MINT and made-up markets, whose false starts are put there by hand |
Main number: reward after costs less E1's (gold's form for S3), x 10. **Pass:** above 0 after Holm, above 0 at doubled cost, in both halves, and (S1, S2, S4) better than random twins by two errors. **Useful:** +.5 point. Typical worst fall at equal swing beside it. Left out on purpose: waiting, trailing stops, cutting in storms, slow starts by time or proof: each has a panel result.

## Count
11 main tests (H1, P1-P6, S1-S4), Holm over 11, two-sided. Sections 2 and 3 use years seen in other studies: the best word is "promising". H1's exam years were unread: "promising" too until a second person rebuilds it. After a failure: cause, root, one second design with its own written plan (PLAN2.md).

## After the seal
1. H1 run first; then, before any result of sections 2 and 3: a placebo run (each part replaced by its own sizes moved by 37%, every sixth market) showed that half-year errors are too small for parts that stay on for years (brake "-.37 (.07)"). **From now on the error of every part against random twins is the larger of the half-year error and the spread over the 100 draws (one shift for all markets).**
2. H1's pool starts in July 1857, after its last gap (the code wanted an unbroken run).
3. Still before any real result. The placebo also showed that a shift of a few weeks lets the twin see the future (the size of next month knows this month's return). Shifts now lie between 260 days in position (at most 35% of them) and 30 days short of the full circle; markets with fewer than 300 days in position are left out.
4. Still before any real result. With these repairs 4 placebo runs x 10 parts give no skill beyond 1.9 errors. The money numbers of S1-S4 use the larger error too (a placebo "S2" showed -.40 (.10) by half-years alone).
5. After the opening: the T-bill file used (/tmp/ext/dtb3.csv) begins late and 3% was filled in before. Replaced by the full file (from 1954) and everything in sections 2 and 3 was run a second time with unchanged settings. First results: out_*_first.txt.
