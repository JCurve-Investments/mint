"""After looking: res.book(hold=5) changes its position every day, so a 5-day clue pays daily trading. Here the same clues are truly held: position = mean of the last h daily clues, moved a little each day. No sign or setting of a clue changes."""
from lib import *
import lib, res as R0
from a_fut import *
import a_fut
def truehold(z, r, cost, hold=5, late=0):
    r = r.fillna(0); z = z.reindex(r.index).ffill(limit=5).clip(-2.5, 2.5); v = ((r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5); h = ((z * .10 / 365 ** .5 / v).clip(-1.5, 1.5).fillna(0)).rolling(hold, min_periods=1).mean().shift(1 + late).fillna(0); t = h.diff().abs().fillna(0); g = h * r; return g, g - t * cost, g - 2 * t * cost
R0.book = truehold; lib.OUT = "/tmp/work/info/hold"; os.makedirs(lib.OUT, exist_ok=True); a_fut.OUT = lib.OUT
a_fut.trend(); a_fut.stocks()
import b_coin as B; B.OUT = lib.OUT; B.disp(); B.views()
a_fut.shares(); a_fut.liq()
j = lambda c: json.load(open(f"{lib.OUT}/{c}.json")); q = j("TRENDFUND-GOLD")["new"]["of these, with the largest markets only"]; print({k: q[k]["sr"] for k in ("basket_gross", "basket_net", "basket_net2")}, q["basket_gross"]["se"], q["by_market"])
