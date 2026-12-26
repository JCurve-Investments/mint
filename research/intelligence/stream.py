"""Turns prices into the rows the learner reads: what the frozen Best MINT book held and earned in each asset, day by day."""
import json
import numpy as np
import core as C

HOURS = (0, 6, 12, 18)
FUNDING, BILL = .03, .025                    # flat yearly rates for the past, as in MINT's own history; new days use the real ones


def btc_books(prices):
    """prices: {'YYYY-MM-DDTHH:00:00Z': close}. Returns days and one full 4 x n table of 6-hour marks; a hole repeats the last price."""
    k = sorted(prices)
    t = np.arange(np.datetime64(k[0][:10], "D"), np.datetime64(k[-1][:10], "D") + np.timedelta64(1, "D"))
    grid = [[None] * len(t) for _ in HOURS]
    last = prices[k[0]] if not isinstance(prices[k[0]], list) else prices[k[0]][0]
    for j, d in enumerate(t):
        for i, h in enumerate(HOURS):
            x = prices.get(f"{d}T{h:02d}:00:00Z", last)
            last = x[0] if isinstance(x, list) else x
            grid[i][j] = last
    return [str(d) for d in t], np.array(grid, float)


def history_btc(days, grid, start):
    """gain[j], weight[j]: from midnight j-1 to midnight j, mean of the four books, each bought at its own decision price."""
    n = grid.shape[1]
    gain, weight = np.zeros(n), np.zeros(n)
    marks = [grid[0], grid[1], grid[2], grid[3], np.r_[grid[0][1:], grid[0][-1]]]
    for b in range(4):
        p = grid[b]
        on, _ = C.trend("btc", days, p)
        held, cost = C.book("btc", p, on, start)
        for s in range(4):                                # segment s of day j: mark s to mark s + 1
            w = held if s >= b else np.r_[0, held[:-1]]
            q = p if s >= b else np.r_[p[0], p[:-1]]
            gain[1:] += (w * (marks[s + 1] - marks[s]) / q)[:-1] / 4
            weight[1:] += w[:-1] / 16
        gain[1:] -= cost[:-1] / 4
    return gain, weight


def history_gold(days, p, start):
    on, _ = C.trend("gold", days, p)
    held, cost = C.book("gold", p, on, start)
    w = np.zeros(len(p)); w[2:] = held[:-2]
    gain = w * C.returns(p)
    gain[2:] -= cost[:-2]                                 # a cost is counted in the first row the new weight earns, so the size of that row applies to it
    return gain, w


def rows(asset, days, p, gain, weight, first, last=None):
    """Everything learner.learn needs. Situations are shifted by two closes: row j is sized on close j-2."""
    c = C.conditions(asset, days, p)
    s, v = C.SPEC[asset], np.nan_to_num(C.volatility(p))
    fin = FUNDING / 365 if asset == "btc" else BILL / 252
    out = []
    for j in range(max(first, 3), last or len(p)):
        out.append(dict(date=days[j], gain=float(gain[j]), weight=float(weight[j]), finance=fin, unit_cost=s["fee"] + s["slip"] + .02 * float(v[j - 1]),
                        cond={k: bool(c[k][j - 2]) for k in c}, prev_cond={k: bool(c[k][j - 3]) for k in c}))
    return out


def past(btc_file, gold_file, start_btc="2016-03-15", start_gold="2002-01-02"):
    b, g = json.load(open(btc_file)), json.load(open(gold_file))
    d, grid = btc_books({k: v for k, v in b.items() if k <= "2025-07-01T00:00:00Z"})
    s = d.index(start_btc)
    out = {"btc": rows("btc", d, grid[0], *history_btc(d, grid, s), s + 1)}
    gd = sorted(k for k in g if k <= "2025-06-30"); gp = np.array([g[k] for k in gd], float)
    s = next(i for i, x in enumerate(gd) if x >= start_gold)
    out["gold"] = rows("gold", gd, gp, *history_gold(gd, gp, s), s + 1)
    return out
