# T5, old Bitcoins waking up: form frozen 1 January 2027, before any later day is read
Source: metrics/obm_spent_value_ge365d_btc_daily and obm_supply_btc_daily of github.com/diegorllanos/open-bitcoin-metrics (or the same sums from any full node). Price: CoinMetrics PriceUSD (label D = end of day D, UTC).
W(D) = log(sum of 7 days to D of Bitcoins spent that were at least 365 days old / supply); less its 365-day mean, over its 365-day swing; cut at 3. Young = the same for coins under 155 days.
Test 1: partial rank link of W(D-1) with log price(D+5)/price(D), after the 30-day move and Young. Expected PLUS. Error: 400 time shifts of at least 60 days.
Test 2: book = 5-day mean of clip(W/2,-1,1) x .4/sqrt(365)/60-day swing, at most 1 either way, 5 bp a side, .01% a day. Expected Sharpe above 0.
One look. Seen so far: to 30 June 2025. 1 July 2025 to 31 December 2026 (549 days) would give a link error near .08, so it can refute (a clearly negative value) more easily than prove.
