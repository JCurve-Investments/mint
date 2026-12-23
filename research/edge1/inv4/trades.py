"""Trade dates and sides of the simple Bitcoin book (no prices or results printed). Position w[t] earns r[t+1], so a change dated t trades just after the end of day t."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "intel1"))
from perfect import *
B = Bench("btc"); W = B.on * B.size; h = 0.; was = 0.; L = []
for t in range(len(W)):
    if abs(W[t] - h) > .1 or B.on[t] != was:
        if abs(W[t] - h) > 0: L.append((B.c.index[t], float(W[t] - h)))
        h = W[t]
    was = B.on[t]
L = [(str((d + pd.Timedelta(days=1)).date()), round(x, 4)) for d, x in L if pd.Timestamp("2020-01-01") <= d < pd.Timestamp("2025-06-29")]
json.dump(L, open("out/book_trades.json", "w")); q = [x for x in L if "2023-05-17" <= x[0] <= "2024-03-30"]; print(len(L), len(q), q[:5], sum(abs(x[1]) for x in L) / 5.5)
