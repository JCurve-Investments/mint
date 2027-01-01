# GOLDOPT: what does it really cost to sell gold protection? Written 1 January 2027, before any quote was seen
Question: options/ needs the cost of a capped one-month variance sale on GLD. Income was +.65 at 1 volatility point, about 0 at 2.1, -.05 at 2.2.
Source: GLD option quotes (bid, ask) from Yahoo's public option page. No price level, direction or strategy result is computed or shown, only widths.
Per snapshot, expiry nearest 30 days (20 to 45): volatility from mid prices by Black-Scholes; forward from put-call parity at the strike nearest the price.
- C1 half spread at the price: (ask - bid) / 2 / vega, volatility points, mean of call and put.
- C2 the whole capped book: out-of-the-money options weighted 1/strike² from the price out to two monthly swings, sold at the bid, and the same total of wing options bought at the ask; cost in points = money lost against mid / money change for one volatility point.
- C3 index less what the mid of that book pays (gap to ^GVZ), points.
Total cost = C2 + C3. Usable quote: bid above 0, ask above bid. Under 8 usable strikes the snapshot is void.
**Marks (median over days, at least 40 trading days):** at or under 1: cheap enough to go on. At or over 2.1: closed. Between: cannot tell.
A snapshot outside 09:45 to 15:45 New York is stale: reported as such, never counted towards the 40.
## Amendment 1 (1 January 2027, after one stale reading that does not count: book .79, index gap 2.57)
Readings on Mondays and Thursdays near 13:10 New York, 20 counted readings instead of 40 days, because widths change slowly. Marks unchanged. Early stop after 10 counted readings only if all are on the same side of a mark.
