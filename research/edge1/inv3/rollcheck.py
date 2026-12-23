"""Do contract jumps sit where the exchange rule says? Mean size of move at each day around the expected last trading day / ordinary days. No clue, no direction."""
from data3 import *
for m in POOL + NEW + ["GC"]:
    c = close(m); r = np.log(c).diff().abs().clip(upper=.25); k = rolls(m, c.index); b = r.median(); print(m, len(k), " ".join(f"{o:+d}:{np.nanmean(r.values[(k + o)[(k + o > 0) & (k + o < len(r))]]) / r.mean():.2f}" for o in range(-6, 7)), "gaps", int((c.index.to_series().diff().dt.days > 5).sum()), "stale %.2f" % (r == 0).mean(), "|r|>8sd", int((r > 8 * r.ewm(halflife=60).std().shift(1)).sum()))
