"""FWD-PIC judging (FWD_PIC_PREREG.md). usage: evaluate.py verdict (from 4 January 2029; second look from 2 January 2031)"""
import datetime as dt, math, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from reader import START, UTC, fetch, files, intact, rows
LOOKS = [(104, dt.date(2029, 1, 4), .02), (208, dt.date(2031, 1, 2), .04)]; COST = dict(share=.0005, other=.0004)
def outcome(r, bars):
    """Return (log) from the first price available after the record to the 10th close after the signal day. bars: t, day, o, h, l, c, v, adj."""
    k = [i for i, b in enumerate(bars) if str(b[1]) == r["week"]]
    if not k or k[0] + 1 >= len(bars): return None
    i = k[0]; end = min(i + 10, len(bars) - 1); log = dt.datetime.fromisoformat(r["logged"].replace("Z", "+00:00")).timestamp()       # a market that stopped trading ends at its last close
    if r["market"].endswith("=X"): a = float(r["quote"])                       # currencies trade at the time of the record
    else:
        j = next((j for j in range(i + 1, end + 1) if bars[j][0] > log), None)
        if j is None: return None
        b = bars[j]; a = (b[2] if b[2] > 0 else b[5]) * b[7] / b[5]
    return math.log(bars[end][7] / a)
def fallback(r, C):
    """For a market whose prices the source has deleted: from the quote saved with the record to the close saved two weeks later, or to the last one saved before that. C: {market: {week: saved close}}."""
    d = dt.date.fromisoformat(r["week"]); q = [C[r["market"]][k] for k in (str(d + dt.timedelta(days=7 * n)) for n in (1, 2)) if k in C[r["market"]]]; return math.log(q[-1] / float(r["quote"])) if q else 0.
def ranks(x): x = np.asarray(x); return np.array([(x < y).sum() + ((x == y).sum() + 1) / 2 for y in x])
def week(R, kind, Y):
    """Rank link and long-short profit (%, after costs) of one group in one week."""
    q = [(float(r["score"]), y / float(r["vol"]), y) for r in R if r["kind"] == kind and r["late"] == "0" and (y := Y.get((r["week"], r["market"]))) is not None]
    if len(q) < 20: return None
    s, z, y = map(np.array, zip(*q)); k = ranks(s) / len(s); top, low = k > .9, k <= .1; g = np.r_[y[top], -y[low]] - 2 * COST[kind]; return len(q), float(np.corrcoef(ranks(s), ranks(z))[0, 1]), float(100 * g.mean())
def t_test(x):
    """x: one value per planned week, NaN if missing. One-sided Student test on 4-week averages."""
    b = [np.nanmean(x[i:i + 4]) for i in range(0, len(x) - 3, 4) if np.isfinite(x[i:i + 4]).any()]; n = len(b); m, s = float(np.mean(b)), float(np.std(b, ddof=1)); t, v = m / s * n ** .5, n - 1
    k = math.exp(math.lgamma((v + 1) / 2) - math.lgamma(v / 2)) / (v * math.pi) ** .5; u = np.linspace(0, abs(t), 4001); f = k * (1 + u * u / v) ** (-(v + 1) / 2); a = float(((f[1:] + f[:-1]) / 2 * np.diff(u)).sum()); return dict(mean=m, se=s / n ** .5, p=.5 - a if t > 0 else .5 + a, blocks=n)
def judge(W, Y, weeks, level):
    """W: {week: rows}. weeks: every planned Wednesday."""
    link, gain = np.full(len(weeks), np.nan), np.full(len(weeks), np.nan)
    for i, d in enumerate(weeks):
        q = {k: week(W.get(d, []), k, Y) for k in COST}; q = {k: v for k, v in q.items() if v}
        if q: link[i] = sum(v[0] * v[1] for v in q.values()) / sum(v[0] for v in q.values())
        if "other" in q: gain[i] = q["other"][2]
    miss = float(np.isnan(link).mean())
    if miss > .1: return dict(verdict="INVALID: more than 10% of weeks missing", missed=miss)
    a, b = t_test(link), t_test(gain); return dict(missed=miss, skill=a, skill_passes=a["p"] < level, profit_funds_currencies_indexes=b, profit_passes=b["p"] < level)
def verdict():
    today = dt.datetime.now(UTC).date(); L = [x for x in LOOKS if today >= x[1]]
    if not L: print("Too early: no result may be worked out before", LOOKS[0][1]); return
    if not intact(): print("STOPPED: rules or records were changed"); return
    n, _, level = L[-1]; weeks = [str(START + dt.timedelta(days=7 * i)) for i in range(n)]; W = {f[:-4]: rows(f) for f in files()}; C = {}; [C.setdefault(r["market"], {}).__setitem__(k, float(r["close"])) for k, v in W.items() for r in v]; W = {k: v for k, v in W.items() if k in weeks}; M = sorted({r["market"] for v in W.values() for r in v}); a = dt.datetime.combine(START, dt.time(), UTC) - dt.timedelta(days=10)
    def one(m):
        try: return fetch(m, a)[1]
        except RuntimeError as e:
            if "404" in str(e): return []                                      # deleted by the source; any other failure stops the verdict: run it again
            raise
    with ThreadPoolExecutor(8) as ex: P = dict(zip(M, ex.map(one, M)))
    Y, lost = {}, 0
    for r in (r for v in W.values() for r in v):
        y = outcome(r, P[r["market"]]); lost += y is None; Y[r["week"], r["market"]] = fallback(r, C) if y is None else y
    print(f"{sum(map(len, W.values()))} rows, {lost} judged from saved prices; look at {n} weeks, level {level}:", judge(W, Y, weeks, level))
if __name__ == "__main__" and sys.argv[1:] == ["verdict"]: verdict()
