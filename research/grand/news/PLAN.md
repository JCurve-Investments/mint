# News: where the step from headline to profit breaks (written before any outcome was computed)
Done before this plan, without looking at returns after headlines: the clock check, counts of stories and events, and a public download of hourly prices for the coins named in 100 or more headlines (the coins in h1.parquet are small ones with only 243 named events). The clock check compared headline times with moments of known events and with minute-by-minute Bitcoin movement.

## Clock
Stamps are Tehran wall-clock time: 3.5 h ahead, but **4.5 h ahead inside Iranian summer time** (21/22 March to 21/22 September of 2020, 2021 and 2022). Blockworks is dropped (one stamp two hours before the event it reports). Data end: headlines 1 Feb 2025; every price cut before 1 July 2025.

## Definitions (heads.py, coins.py)
- Price talk: title has price, chart, forecast, question or listicle words. Other titles are "real news".
- First report: likeness to every headline of the previous 48 h below 0.4 (word overlap, rare words weighted by earlier months only). Repeat: 0.4 or more.
- Big story: first report, real news, on Bitcoin or the whole market, that 2+ other sources repeat within 6 h (known only later; used for the map alone).
- Confirmed story: the same, but the second source comes within 60 minutes. Clock starts at the second source, so it is knowable.

## Confirmatory tests (Holm with the rest of GRAND-1)
**N1 Late publication.** Big stories (about 1,100). Extra Bitcoin movement = squared 5-minute returns divided by the variance of the day ending 2 h before the stamp, less the mean of 20 matched random times (within 45 days, same half hour of day, same weekday/weekend type, nearest volatility, no big story within 2 h). Main number: extra movement in the 120 minutes before the stamp minus that in the 120 minutes after. One-sided: before is larger. Also given as a share.
**N2 Coins.** Events: 3-hour move of a coin, after removing the median coin's move (beta shrunk half way to 1), of 3 or more of its own trailing 30-day standard deviations; then 24 h lock. News: a headline naming the coin (any type) between 6 h and 10 minutes before the decision hour. Each news event is matched to the 5 nearest events without news (same direction, within 90 days, same half of the coins, nearest in size and coin volatility). Main number: 24 h market-adjusted return in the direction of the move, news minus no news, on the **untouched** half (coins sorted by name, every second one; 592 news events). One-sided: news continues more. Returns clipped at +-50%.
Money check: the news group alone after 0.30% round trip must also be above zero.
**N3 Bitcoin repair.** Confirmed stories (about 1,290). At 10 minutes after the second source, follow the direction of the move since 120 minutes before it, if that move is at least 1 standard deviation, for 24 h. Main number: return in that direction, minus that of the 5 nearest matched moves with no confirmed story in the previous 3 h (within 90 days, hour of day within 3 h, nearest in size and volatility). One-sided: news continues more. Money check: after 0.20% round trip.

Errors: clusters by calendar week, counting how often each control is reused; normal p. Pass: Holm p < .05 and money check above zero. Miss: "no" if the 95% range excludes a useful effect (0.5% for N2, 0.3% for N3), otherwise "cannot tell".
Power guess: N2 error about 0.35%, so 80% power at about 0.9%. N3 error about 0.15%, 80% power at about 0.4%. Smaller effects would be missed.

## Always shown
N2: discovery half; 72 h; moves of 2 and 2.5; real news only and price talk only; entry 1 h later; same coin controls; regression with coin and quarter effects. N3: 1, 4, 72 h; no size limit and 2 standard deviations; likeness 0.3 and 0.5. N1: likeness 0.3 and 0.5, all first reports, repeats, price talk, and only after 22 Sept 2022 (where the clock is surest).

## Descriptive, no pass mark
- Leak map: share of the move from -2 h to +24 h done by the stamp, +1, +5, +15, +60 min, in two ways: extra movement, and how much of the final move is explained; next to matched random times and what plain passing of time would give.
- Release days: 47 US inflation releases with a known minute. Share of the first-hour reaction done when the first headline appears.
- Perfect reader: average size of the next move from 0, 1, 5, 10, 30, 60 min (hold 1, 4, 24 h), after 0.2% round trip, accuracy to break even = 0.5 + 0.1%/average size. Shown for news and for random times, because knowing the next move is worth the same without any news. The part news can claim is the extra movement left after the entry; the same sums are given for it.
- Risk: next-day realised variance, log model on past day/week/month variance and today's jump, with and without a count of big-story hours around the jump; fitted on past only, scored out of sample.
Methods are first run on made-up prices with and without a planted effect.

## Amendments
1. (after the first N2 run) That run showed coins rising about 1% a day "against the market" after moves in both directions, which is impossible as a trade. Cause: my market was the sum of hourly medians, and coin returns are skewed, so that sum loses 1% a day on its own. The events stay exactly as they were. The return after entry is now the coin's simple return less beta times the simple return of an equal-money basket of all listed coins bought at the same hour. The news-minus-no-news difference barely depends on this because both groups carry the same fault; the money check did. Both versions are reported.
