# OVERNIGHT, third cycle. Plan, 1 January 2027, before any return was computed
Seen so far: only which minutes exist per half hour and the size of minute ranges without sign (cover.py).

## Was this looked at before?
c2/income/LEDGER.csv, lib2.py, score2.py, lead2.py: design 2 (buy after a falling last hour, hold the night) ran on `US=['spxusd','nsxusd','udxusd']` only. The foreign indexes were used for (a) the last half hour BEFORE their close (design 1, both periods), (b) why2.py: ten-minute pieces up to ONE HOUR AFTER the close, signed by the DAY's move, averaged over all index markets with the US, to 2016 only ("part of the push is given back in the first ten minutes"), (c) c2/learn: daily and weekly trends and breaks over two hours. Never for this form: no last-hour signal, no hold to another market's opening, no result per market after its close. So: clean for this form, with one faint hint from (b), which partly overlaps Tokyo's hold of one to two hours before 2017. The form itself is taken over unchanged from the US, so nothing is chosen here.

## Reason
Dealers take over selling near the close and are paid for holding it until the next deep market opens (Boyarchenko, Larsen, Whelan).

## Clocks by one fixed rule
Signal: last hour of continuous trading. In: five minutes after the closing auction's end. Deep markets: London 08:00 and New York 09:30 (local time, summer time followed). Out: the first of these two OPENINGS after the entry.
| Market | Close | In | Next deep opening = out | Hold | Night crossed (17:00 New York)? |
|---|---|---|---|---|---|
| Nikkei | 15:00 Tokyo (15:30 from 5 Nov 2024) | 15:05 (15:35) | London 08:00 same day | 1 h summer, 2 h winter | no |
| Hang Seng | 16:00 Hong Kong | 16:10 | New York 09:30 same day | 5.3 or 6.3 h | no |
| DAX, CAC, Euro Stoxx (to 14 Dec 2018) | 17:30 Berlin | 17:40 | London 08:00 next trading day | 15 h | yes |
| FTSE | 16:30 London | 16:40 | London 08:00 next trading day | 15 h | yes |
**A correction to the question before any result:** Hong Kong closes at 08:00 London time in winter and 09:00 in summer. London is already open, there are no thin hours "until London opens". So the mechanism's clean place is Tokyo alone; Hong Kong counts only in so far as London cannot take Hong Kong shares before New York's listings open. Futures in Hong Kong had no evening session before April 2013: it starts then.

## The mechanism's own predictions
P1 Strongest in Tokyo; Hong Kong weaker; Europe weak or absent (New York is open for 4.5 more hours). P2 Grows with the fall (more than one 60-day swing against less) and on wild days (own trailing swing, and VIX of the evening before, above their medians). P3 Nothing for a buyer after a rising last hour. P4 In Tokyo the pay is complete by London's opening: no more from there to New York's opening.

## Main form (one)
After a falling last hour buy. Size = fall / its trailing 60-day swing, cap 2, divided by the 60-day swing of the hold (known days only), exactly as US design 2. Europe = mean of its markets. Group = mean of Japan, Hong Kong, Europe, each from its first day; a closed region counts as nothing that day.
**Main number: the group's Sharpe after costs, all days November 2010 to 21 March 2025, with its t from monthly sums.** No choice is made, so no part is held back; to 2016 and from 2017 are both shown.
Costs bp a round trip: Nikkei 3 (one tick of the small contract is 2.5), Hang Seng 2, DAX CAC FTSE 1.5, Euro Stoxx 3; also twice. Financing: Japan and Hong Kong none when closed the same day; Europe shown with 1 bp a calendar night (futures carry near 4%) and 2 bp (retail contract, rate plus 3%).

## Pass: all of
1 net Sharpe at least .5; 2 t at least 2; 3 above zero at twice the cost; 4 best tenth of placebo clocks by gross Sharpe; 5 beats always long, same hours and same mean size, by more than one error; 6 beats the same rule after a RISE (buying) by more than one error. A Partly solved mark at most, since Europe and America share shocks with the US result.
Placebo clocks: the whole rule moved by k half hours, |k| at least 2, same hold, kept if it has 60% of the own trades; 2,000 draws of one such clock per region.
Power: 14.3 years. A true .5 gives 1.9 errors on average and passes mark 2 in 46 of 100; .73 in 78. A miss therefore does not show zero; the error is given.

## Second forms (description only, at most three)
S1 sell after a rise. S2 out at the market's own next opening. S3 Japan from London's opening to New York's (P4).
Second design only if the cause found can be changed; any figures on these years would then be description, since all years are open.
