#!/usr/bin/env python3
"""MI-1 Track C2: secondary checks written after the main results: robustness of the two nulls and an attack on the strongest secondary number
(forced DOWN moves, 4 h hold). Nothing here can be a pass. `attack.py verify` re-downloads official 1 h bars and recomputes outcomes in separate code."""
import sys, json, zlib, warnings
import numpy as np, pandas as pd
import panel as P, stats as S, universe as U
MODE = sys.argv[1] if len(sys.argv) > 1 else ""; sys.argv = ["x"]; import run as R  # noqa: E402
warnings.filterwarnings("ignore"); o = {}; T = P.T
def alt(e): return e[e.coin != "BTCUSDT"].reset_index(drop=True)
def both(e, y=None): return {t: R.q(e, t, y) for t in R.F}
def drop_infl(e, t, by, k):
    x = R.pick(e, t); x = x[np.isfinite(x.y)]; fr, yr = S.fwl(S.mat(x, R.F[t]), x.y.values, np.ones(len(x))); c = fr @ yr / (fr @ fr); u = pd.Series(fr * (yr - c * fr), x.index).groupby(x[by]).sum().sort_values()
    bad = u.index[:k]; return {**R.q(e[~e[by].isin(bad)], t), "dropped": [str(b)[:10] for b in bad]}   # the k groups pushing hardest towards reversal
def dayfe(e, t):
    x = R.pick(e, t); x = x[np.isfinite(x.y)]; X = S.mat(x, R.F[t]); d = S.codes(x.day); n = np.bincount(d).astype(float); dm = lambda a: a - (np.bincount(d, a) / n)[d]
    M = np.column_stack([dm(X[:, j]) for j in range(X.shape[1])])
    f = M[:, 0]; Z = M[:, 1:]; b = np.linalg.lstsq(Z, np.c_[f, dm(x.y.values)], rcond=None)[0]; fr, yr = f - Z @ b[:, 0], dm(x.y.values) - Z @ b[:, 1]; c, se, _ = S.crse(fr, yr, S.codes(x.week)); return dict(coef=float(c), se=float(se), ci90=[float(c - 1.645 * se), float(c + 1.645 * se)])
def main():
    e = alt(R.prep("net")); u = pd.read_csv(f"{P.OUT}/universe.csv", parse_dates=["last_trade"]); dead = set(u.s[u.last_trade < P.CUT - T("2D")])
    w = e.y.clip(*e.y.quantile([.01, .99])); o["winsor_1_99"] = both(e, w); o["rank_outcome"] = both(e, e.y.rank(pct=True) - .5); o["day_fixed_effects"] = {t: dayfe(e, t) for t in R.F}
    o["drop_delisted_coins"] = both(e[~e.coin.isin(dead)]); o["delisted_coins_only"] = both(e[e.coin.isin(dead)]); o["drop_5_days"] = {t: drop_infl(e, t, "day", 5) for t in R.F}; o["drop_3_coins"] = {t: drop_infl(e, t, "coin", 3) for t in R.F}
    k5 = P.k5; import functools
    @functools.lru_cache(4)
    def kv(s): d = k5(s).copy(); d["vw"] = (d.qv / d.v).where(d.v > 0, d.o); return d
    P.k5 = kv; o["entry_exit_at_bar_average_price"] = both(alt(R.prep("net", px="vw"))); P.k5 = k5
    o["volume_cut"] = {c: R.q(alt(R.prep("net", relv_cut=c)), "P2") for c in (.5, .7, .85, 1.0, 1.15, 1.3, 1.5)}; o["oi_cut"] = {c: R.q(alt(R.prep("net", oi_cut=c)), "P1") for c in (.01, .02, .05, .1, .2)}
    for z in (2.5, 4.0, 5.0): o[f"z_{z}"] = both(alt(R.prep("net", z)))
    x = e.copy(); x["VOLZ"] = (x.relv - x.relv.mean()) / x.relv.std(); x["DOIZ"] = -(x.doi_q.fillna(.5) - .5) / x.doi_q.std()
    def cont(x, f, F): y = x[np.isfinite(x.y)]; b = S.boot(S.mat(y, F), y.y.values, np.ones(len(y)), S.codes(y.week), 2000); c = S.crse(*S.fwl(S.mat(y, F), y.y.values, np.ones(len(y))), S.codes(y.week)); return dict(coef=float(c[0]), ci90=[float(q) for q in np.quantile(b, [.05, .95])])
    o["continuous_per_sd"] = {"log volume (thin theory predicts +)": cont(x, "VOLZ", ["VOLZ", "INFO", "FORCED"]), "open-interest fall (forced theory predicts -)": cont(x[x.hasoi], "DOIZ", ["DOIZ", "INFO", "THIN"])}
    # the strongest secondary number: forced DOWN moves, short holds
    D = o["forced_down"] = {}
    for h in (1, 4, 24):
        q = alt(R.prep("net", hold=h)); d = q[q.s < 0].reset_index(drop=True); a = D[f"{h}h"] = dict(reg=R.q(d, "P1"), drop_5_days=drop_infl(d, "P1", "day", 5), day_fe=dayfe(d, "P1"), delay60=R.q((lambda z: z[z.s < 0])(alt(R.prep("net", hold=h, delay=60))), "P1"))
        a["by_year"] = {int(y): R.q(d[d.t.dt.year == y], "P1") for y in range(2022, 2026)}; fc, fb = R.funding(d, 5, h); n, g, c, fu = R.fade(d, d.rc.values, d.rb.values, fc, fb, parts=True); un = R.fade(d, d.rc.values, d.rb.values, fc, fb, hedge=False); m = (d.FORCED & d.hasoi).values; w = d.week.values
        a["buy_after"] = dict(gross=R.cmean(g[m], w[m]), net_x1=R.cmean(n[m], w[m]), cost=float(np.nanmean(c[m])), unhedged_net=R.cmean(un[m], w[m]), other_down_moves_net=R.cmean(n[~m & d.hasoi.values], w[~m & d.hasoi.values]))
    json.dump(o, open(f"{P.OUT}/attack.json", "w"), indent=1, default=float); R.show(o)
def verify(k=400):
    """official 1 h bars, spot-checked: outcome from the open of the hour after the window to the open 24 h later (delay 0), recomputed without panel.py/stats.py"""
    e = alt(R.prep("net", delay=0)); x = e.sample(k, random_state=1); files = {}
    from concurrent.futures import ThreadPoolExecutor
    need = {(c, str(t.to_period("M"))) for c, t0 in zip(x.coin, x.t) for t in (t0.tz_localize(None) + T("1h"), t0.tz_localize(None) + T("25h"))}; need |= {("BTCUSDT", m) for _, m in need}
    def g(a):
        b = U.get(f"{U.B}data/futures/um/monthly/klines/{a[0]}/1h/{a[0]}-1h-{a[1]}.zip"); 
        if b is None: return a, {}
        L = [l.split(",") for l in U.unzip(b).decode().splitlines() if l[:1].isdigit()]; return a, {int(l[0]) // 3600000: float(l[1]) for l in L}
    with ThreadPoolExecutor(12) as ex: files = dict(ex.map(g, need))
    px = {}; [px.setdefault(a[0], {}).update(v) for a, v in files.items()]; A, B = [], []
    for r in x.itertuples():
        h = int(r.t.timestamp()) // 3600 + 1; c, b = px[r.coin], px["BTCUSDT"]
        if all(j in d for d in (c, b) for j in (h, h + 24)) and np.isfinite(r.y): A.append(np.sign(r.z) * (np.log(c[h + 24] / c[h]) - r.beta * np.log(b[h + 24] / b[h])) / (r.sig * 24 ** .5)); B.append(r.y)
    A, B = np.array(A), np.array(B); v = dict(sampled=k, compared=len(A), corr=float(np.corrcoef(A, B)[0, 1]), max_abs_diff=float(np.abs(A - B).max())); print(v); json.dump(v, open(f"{P.OUT}/verify.json", "w"))
if __name__ == "__main__": verify() if MODE == "verify" else main()
