"""RESTING-1: minute-by-minute fills. usage: fills.py align trend pair funding"""
import json, os, sys
import numpy as np, pandas as pd
from scipy import stats as st
W = os.environ.get("MIN", "/tmp/w/d"); HERE = os.path.dirname(os.path.abspath(__file__)); END = 1751328000; STRICT = os.environ.get("STRICT", "1") == "1"; D = 86400
def save(n, o): json.dump(o, open(f"{HERE}/out/{n}.json", "w"), indent=1, default=lambda v: round(float(v), 5)); print("##", n, json.dumps(o, default=lambda v: round(float(v), 4)))
def blk(x, t, days=28):
    """Mean and error, blocks of 4 weeks; one-sided p for a mean above 0."""
    x = np.asarray(x, float); k = np.isfinite(x); x, t = x[k], np.asarray(t)[k]; g = pd.Series(x).groupby(t // (days * D)).agg(["sum", "size"]); v = x.mean(); e = float(((g["sum"] - v * g["size"]) ** 2).sum() ** .5 / len(x)); return dict(value=float(v), se=e, lo=v - 1.645 * e, hi=v + 1.645 * e, p=float(st.norm.sf(v / e)), n=len(x), blocks=len(g))
def grid(f, a, b=END, fill=True):
    """open, high, low, close on every minute; empty minutes take the last price"""
    x = pd.read_parquet(f"{W}/{f}.parquet"); assert x.t.max() < END; x = x.set_index("t").reindex(np.arange(a, b, 60)); v = x.v.fillna(0).values; c = x.c.ffill().values; h = np.where(v > 0, x.h, np.nan); l = np.where(v > 0, x.l, np.nan)
    if f.startswith("trade_") and STRICT: o = x.o.values; h, l = np.where(h > o, h, np.nan), np.where(l < o, l, np.nan)      # Kraken candles open at the PREVIOUS close, so a high or low equal to the open is no proof of a new trade (found by the Devil's Advocate)
    return dict(a=a, c=c, h=h, l=l, v=v)
def bookg(s):
    x = pd.read_parquet(f"{W}/book_{s}.parquet").drop_duplicates("t").set_index("t").sort_index(); assert x.index.max() < END; a = int(x.index[0]); x = x.reindex(np.arange(a, END, 60)).ffill(limit=5); return a, x.bid.values, x.ask.values, x.bl.values, x.al.values
def align():
    a, B, A, _, _ = bookg("PF_XBTUSD"); c = grid("trade_PF_XBTUSD", a)["c"]; m = np.log((A + B) / 2); c = np.log(c); O = {}
    for k in (-2, -1, 0, 1, 2): O[f"book row t against last trade of minute t{k:+d}"] = 1e4 * float(np.nanmedian(np.abs(m[5:-5] - np.roll(c, -k)[5:-5])))
    O["spread_median"] = 1e4 * float(np.nanmedian(A / B - 1)); O["spread_mean"] = 1e4 * float(np.nanmean(A / B - 1)); O["crossed_share"] = float(np.nanmean(A <= B)); save("align", O)
FEE = dict(kraken=(2., 5.), deribit=(1.5, 3.5))
def rest(P, B, A, i, g, wait, off=0):
    """Order arrives at the start of minute i (book row i+off = state at that moment). Filled in the first minute with a trade strictly beyond the price. Returns minute filled (or -1), limit, price paid."""
    lim = B[i + off] if g > 0 else A[i + off]; w = P["l"][i:i + wait] < lim if g > 0 else P["h"][i:i + wait] > lim; k = int(np.argmax(w)) if w.any() else -1; e = i + wait + off; return k, lim, lim if k >= 0 else (A[e] if g > 0 else B[e])
def trend():
    """MINT's decision hours on Kraken's own book, side of the last 24 h move."""
    R = {}
    for s in ("PF_XBTUSD", "PF_ETHUSD"):
        if not os.path.exists(f"{W}/trade_{s}.parquet"): continue
        a, B, A, bl, al = bookg(s); P = grid(f"trade_{s}", a); off = OFF; rows = []; N = len(B); mid = (A + B) / 2
        for t in range((a // 21600 + 5) * 21600, END - 6 * 3600, 21600):
            d = (t - a) // 60; i = d + 1
            if not np.isfinite([B[i + off], A[i + off], B[i + 245 + off], A[i + 245 + off], mid[d + off], mid[d + off - 1440]]).all(): continue
            g0 = 1 if mid[d + off] > mid[d + off - 1440] else -1
            for g in (g0, -g0):
                now = A[i + off] if g > 0 else B[i + off]; r = dict(t=t, g=g, w=int(g == g0), vol=1e4 * float(np.nanstd(np.diff(np.log(mid[d + off - 1440:d + off + 1])))) * 1440 ** .5)
                for k in (5, 15, 30, 60, 240): q, lim, ex = rest(P, B, A, i, g, k, off); r[f"s{k}"] = 1e4 * g * (now - ex) / now; r[f"f{k}"] = int(q >= 0); r[f"m{k}"] = q
                # re-price every minute: follow the best price, go at once after 30 min
                ex = None
                for j in range(i, i + 30):
                    lim = B[j + off] if g > 0 else A[j + off]
                    if (P["l"][j] < lim if g > 0 else P["h"][j] > lim): ex = lim; break
                r["fc"] = int(ex is not None); ex = ex if ex is not None else (A[i + 30 + off] if g > 0 else B[i + 30 + off]); r["sc"] = 1e4 * g * (now - ex) / now; rows.append(r)
        X = pd.DataFrame(rows); q = X[X.w == 1]; O = {}; f = lambda q, k, v: blk(q[f"s{k}"] + (FEE[v][1] - FEE[v][0]) * q[f"f{k}"], q.t)
        O["MAIN kraken, with the move, 30 min"] = f(q, 30, "kraken"); h = q.t < q.t.median(); O["halves"] = [f(q[h], 30, "kraken")["value"], f(q[~h], 30, "kraken")["value"]]; O["before fees"] = {k: blk(q[f"s{k}"], q.t) for k in (5, 15, 30, 60, 240, "c")}; O["filled"] = {k: float(q[f"f{k}"].mean()) for k in (5, 15, 30, 60, 240, "c")}; O["after kraken fees"] = {k: f(q, k, "kraken") for k in (5, 15, 60, 240, "c")}; O["after deribit fees, kraken's book"] = f(q, 30, "deribit")
        O["against the move"] = f(X[X.w == 0], 30, "kraken"); O["both sides"] = f(X, 30, "kraken"); med = q.vol.median(); O["calm days"], O["stormy days"] = f(q[q.vol <= med], 30, "kraken"), f(q[q.vol > med], 30, "kraken"); O["fee gap needed"] = float(-q.s30.mean() / q.f30.mean()); O["worst 10"] = sorted(q.s30.round(1))[:10]; O["average when not filled"] = float(q.s30[q.f30 == 0].mean()); O["spread"] = 1e4 * float(np.nanmean(A / B - 1)); O["first_day"] = str(pd.Timestamp(q.t.min(), unit="s"))[:10]; R[s] = O; X.to_parquet(f"/tmp/w/trend_{s}.parquet")
    save("trend_orders" + ("" if STRICT else "_before_repair"), R)
def pairs(events, wait=60, late=1):
    """events: list of (unix time of the decision, sg) with sg -1 = sell coins and buy back the perpetual, +1 the reverse. Pair cost against trading both at once, hundredths of a percent of the notional, before fees; plus = resting is worse."""
    a = int(pd.Timestamp("2020-06-24").timestamp()); C = grid("cb_BTC-USD", a); P1 = grid("trade_PI_XBTUSD", a); P2 = grid("trade_PF_XBTUSD", a); sw = int(pd.Timestamp("2022-05-01").timestamp()); O = []
    for t, sg in events:
        P = P1 if t < sw else P2; i = (t - a) // 60 + 1; g = sg; c, h, l, p = C["c"], C["h"], C["l"], P["c"]; r = dict(t=t, g=g); c0, p0 = c[i - 1], p[i - 1]
        if not np.isfinite([c0, p0, c[i + 245], p[i + 245]]).all(): continue
        leg = lambda co, pe: 1e4 * (g * (co / c0 - 1) - g * (pe / p0 - 1))          # buying coins dearer or selling the perpetual cheaper costs
        r["ret7"] = np.nan
        for k in (5, 15, 60, 240):
            w = l[i:i + k] < c0 if g > 0 else h[i:i + k] > c0; m = int(np.argmax(w)) if w.any() else -1; r[f"f{k}"] = int(m >= 0); r[f"m{k}"] = m; e = i + m if m >= 0 else i + k - 1; r[f"c{k}"] = leg(c0 if m >= 0 else c[e], p[e]); r[f"l{k}"] = leg(c0 if m >= 0 else c[e], p[min(e + 1, len(p) - 1)])
        done = None
        for j in range(i, i + 60):
            lim = c[j - 1]
            if (l[j] < lim if g > 0 else h[j] > lim): done = j; break
        r["fc"] = int(done is not None); e = done if done is not None else i + 59; r["cc"] = leg(lim if done is not None else c[e], p[e]); r["single60"] = 1e4 * g * ((c0 if r["f60"] else c[i + 59]) / c0 - 1)
        # both legs rest: each filled only by a trade beyond its own price; leftovers at 60 min
        pw = P["h"][i:i + 60] > p0 if g > 0 else P["l"][i:i + 60] < p0; r["fp"] = int(pw.any()); r["both"] = leg(c0 if r["f60"] else c[i + 59], p0 if pw.any() else p[i + 59]); r["one_legged_min"] = abs((r["m60"] if r["f60"] else 60) - (int(np.argmax(pw)) if pw.any() else 60)); O.append(r)
    return pd.DataFrame(O)
def pair():
    a = int(pd.Timestamp("2020-06-24").timestamp()); C = grid("cb_BTC-USD", a)["c"]; days = np.arange(int(pd.Timestamp("2020-07-08").timestamp()), END - D, D); s = [(int(t), -1 if C[(t - a) // 60] > C[(t - a) // 60 - 7 * 1440] else 1) for t in days]; X = pairs(s); O = {}
    O["MAIN share of a .15% fee gap kept"] = (lambda z: dict(value=z["value"], se=z["se"], lo=z["lo"], hi=z["hi"], p_above_half=float(st.norm.sf((z["value"] - .5) / z["se"])), n=z["n"]))(blk((15 * X.f60 - X.c60) / 15, X.t)); O["pair cost before fees"] = {k: blk(X[f"c{k}"], X.t) for k in (5, 15, 60, 240, "c")}; O["one minute later still"] = {k: blk(X[f"l{k}"], X.t) for k in (5, 60)}; O["filled"] = {k: float(X[f"f{k}"].mean()) for k in (5, 15, 60, 240, "c")}; O["median minutes to fill"] = float(X.m60[X.f60 == 1].median()); O["coin leg alone (as if not hedged)"] = blk(X.single60, X.t); O["both legs rest"] = dict(cost=blk(X.both, X.t), perp_filled=float(X.fp.mean()), minutes_with_one_leg=float(X.one_legged_min.mean()), spread=float(X.both.std())); O["spread of single results"] = float(X.c60.std()); O["worst 10"] = sorted(X.c60.round(1))[::-1][:10]; y = pd.to_datetime(X.t, unit="s").dt.year; O["by_year"] = {int(k): [round(float(v.c60.mean()), 2), round(float(v.f60.mean()), 3)] for k, v in X.groupby(y)}; O["selling coins"], O["buying coins"] = blk(X.c60[X.g < 0], X.t[X.g < 0]), blk(X.c60[X.g > 0], X.t[X.g > 0]); O["other direction"] = blk(pairs([(t, -g) for t, g in s]).c60, days[:len(X)] if len(X) == len(days) else X.t)
    sys.path.insert(0, HERE); from sleeve import run; E = run(); E = E[E.sg != 0]; Y = pairs([(int(d.timestamp()), int(g)) for d, g in E.sg.items() if d > pd.Timestamp("2020-07-01")]); O["MINT's own resize days"] = dict(cost=blk(Y.c60, Y.t), filled=float(Y.f60.mean()), share_of_gap_kept=blk((15 * Y.f60 - Y.c60) / 15, Y.t), p_at_least_half=(lambda z: float(st.norm.sf((z["value"] - .5) / z["se"])))(blk((15 * Y.f60 - Y.c60) / 15, Y.t)), hedge_one_minute_late=blk(Y.l60, Y.t), without_the_worst_day=float(np.sort(Y.c60)[:-1].mean()), waits={k: float(Y[f"c{k}"].mean()) for k in (5, 15, 60, 240, "c")}, both=float(Y.both.mean()), worst=sorted(Y.c60.round(1))[::-1][:5], n=len(Y)); Y.to_parquet("/tmp/w/own_pairs.parquet"); X.to_parquet("/tmp/w/pairs.parquet"); save("pair_orders", O)
# the align check shows that a book row carries the state at the START of its minute, so off = 0
OFF = int(os.environ.get("OFF", "0"))
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
