# FWD-ORDERS: do resting orders save money with live prices? (fixed 23 Dec 2026, before the first scheduled run)
Paper only: public prices are read, no order is sent, no account exists, separate from every portfolio.
- Twice a day (00:01 and 12:01 UTC on odd days, 06:01 and 18:01 UTC on even days: MINT's decision times), nine live order-book snapshots a minute apart on Deribit and Kraken futures (Bitcoin perpetual). Each is one pretend buy and one pretend sell of 0.02 Bitcoin.
- Immediate order: pays half the gap between bid and ask plus the immediate fee. Resting order: joins the queue at the best price; served only after everyone in front has been served (nobody is assumed to cancel), or when a trade goes through the price; after 30 minutes unfilled, it buys or sells immediately at the price of that moment.
- Fees (entry level, from the exchanges' pages, Deribit as changed on 1 Aug 2026): Deribit 0.015% resting, 0.035% immediate; Kraken 0.02% and 0.05%.
- **One main number: average saving in hundredths of a percent, Deribit, buy and sell averaged within a run.** Verdict after 120 runs (about 60 days), or 23 Mar 2027 if fewer. Pass: average at least 1.0, one-sided p below .05 (runs as units), and positive in both halves. Kraken, the price move after fills and the share filled are shown, not tested.
- No early verdict and no change to the rules or code. A missed run is lost.
- A pass means only that MINT's trades could cost less; using it needs AP's approval. The earlier test sessions of 23 Dec are kept in log/pilot and don't count.
