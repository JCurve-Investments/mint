"""RECOVERY-1 step 1: take the eight failed experiments apart. Descriptive, development data only, no new rule is judged here."""
import sys, os, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "eight"))
import lib, run as R
from lib import *
HERE = os.path.dirname(os.path.abspath(__file__))
def save(n, r): json.dump(r, open(f"{HERE}/out/{n}.json", "w"), indent=1, default=lambda o: round(float(o), 4)); print("##", n, json.dumps(r, default=lambda o: round(float(o), 3)), flush=True)
R.save = lib.save = save


def trades(p):
    """All base trades of the four books with their 6-hour paths (log return since the buy, in % ) and vol unit."""
    O = []; l = np.log(p.values); r = pd.Series(np.diff(l, prepend=l[0]), p.index); s = np.sqrt((r ** 2).rolling(80).mean()).values * 2      # daily vol from 20 days of 6-hour moves
    for h in HOURS:
        q = p[p.index.hour == h]; on = on_signal(q); e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        for a, b in zip(e[::2], e[1::2]):
            i = p.index.get_loc(q.index[a]); j = p.index.get_loc(q.index[min(b, len(q) - 1)])
            if j > i and p.index[i] >= pd.Timestamp("2015-10-01"): O.append(dict(i=i, j=j, h=h, s=s[i], path=l[i:j + 1] - l[i], t=p.index[i]))
    return O
def d_signal():
    """1 Poker: is a MINT buy signal a 'breakout' at all?"""
    p = px6(); T = trades(p); l = np.log(p.values); f = lambda k: np.mean([l[t["i"]] > l[max(0, t["i"] - k):t["i"]].max() for t in T]); up = lambda k: np.mean([l[t["i"]] > l[t["i"] - k] for t in T])
    A, Ac, B, Bc = scores(); X = pd.concat([Ac, Bc], axis=1)["2019-06":]; C = X.iloc[::24].corr(method="spearman"); c = kl("spot").c; lc = np.log(c); past, fut = lc - lc.shift(24), lc.shift(-240) - lc
    j = X.iloc[::24]; o = dict(trades=len(T), new_20day_high_pct=100 * f(80), new_5day_high_pct=100 * f(20), price_up_last_day_pct=100 * up(4), price_up_last_5days_pct=100 * up(20), median_hold_days=np.median([(t["j"] - t["i"]) / 4 for t in T]), pct_ended_within_3days=100 * np.mean([(t["j"] - t["i"]) <= 12 for t in T]))
    o["clue_link_with_last_day_then_next_10days"] = {k: [j[k].corr(past.reindex(j.index), method="spearman"), j[k].corr(fut.reindex(j.index), method="spearman")] for k in j}; o["average_overlap_between_clues"] = float(np.abs(C.values[np.triu_indices(len(C), 1)]).mean()); save("d1_poker", o)
def d_flow():
    """2 Byakugan: how long does order-flow information live?"""
    s, u = kl("spot"), kl("um"); o = {}
    for nm, k in (("spot", s), ("perp", u)):
        k = k["2020-01":]; l = np.log(k.c)
        for w in (1, 4, 24): x = 2 * k.b.rolling(w).sum() / k.v.rolling(w).sum() - 1; o[f"{nm} buying {w}h"] = {"same time": x.corr(l - l.shift(w), method="spearman")} | {f"next {f}h": x.corr(l.shift(-f) - l, method="spearman") for f in (1, 4, 24, 120, 240)}
    save("d2_flow", o)
def d_entry():
    """3 L and 4 Dark Souls: does what happens after the buy say anything about the rest of the trade?"""
    p = px6(); T = trades(p); o = {"trades": len(T)}; w = np.array([t["path"][-1] > 0 for t in T]); tot = np.array([t["path"][-1] for t in T]) * 100; o["winners_pct"] = 100 * w.mean(); o["avg_winner_loser"] = [tot[w].mean(), tot[~w].mean()]
    for k, nm in ((1, "6h"), (2, "12h"), (4, "24h"), (8, "2d"), (20, "5d"), (40, "10d")):
        a = [t for t in T if len(t["path"]) > k + 1]; x = np.array([t["path"][k] / (t["s"] * (k / 4) ** .5) for t in a]); y = np.array([t["path"][-1] - t["path"][k] for t in a]) * 100; m = np.array([str(t["t"])[:7] for t in a]); u = x > 0
        import filter1 as F1
        d, se, _ = F1.diff(y, u, m); r, z = F1.rho(x, y, m); o[nm] = dict(still_open=len(a), rest_if_up=y[u].mean(), rest_if_down=y[~u].mean(), difference=d, se=se, rank_corr=r, t=z, avg_price_paid_extra_if_up=100 * np.mean([t["path"][k] for t, v in zip(a, u) if v]), winners_up_by_then_pct=100 * np.mean([t["path"][k] > 0 for t in a if t["path"][-1] > 0]), losers_up_by_then_pct=100 * np.mean([t["path"][k] > 0 for t in a if t["path"][-1] <= 0]))
    # day by day: daily return while the trade is under water or not
    U, W, M = [], [], []
    for t in T: q = t["path"]; U += list(q[:-1] > 0); W += list(np.diff(q) * 400); M += [str(t["t"])[:7]] * (len(q) - 1)
    U, W, M = np.array(U), np.array(W), np.array(M); import filter1 as F1; d, se, z = F1.diff(W, U, M); o["pct_a_day_while_ahead_or_behind"] = [W[U].mean(), W[~U].mean(), d, se]; o["share_of_time_behind"] = float((~U).mean()); save("d34_entry", o)
def keep_band(p, sig):
    """Like books(), but size changes obey the 0.2 trade band, as in version 1 and C1."""
    O = {}
    for h in HOURS:
        Q = p[p.index.hour == h]; g = np.asarray(sig(h, Q), float); V.signal = lambda rule, a, px, g=g: g[None]
        try: O[h] = day(P1.book(p, h)[0])
        finally: V.signal = BASE
    return pd.DataFrame(O).mean(axis=1)
def d_ceiling():
    """1 and 2: how good must a bluff detector be? Half size on the half of buys it likes least; made-up detectors of known quality."""
    p = px6(); T = trades(p); out = np.array([t["path"][-1] for t in T]); g = np.random.default_rng(883); a = books(p)["2015-10-01":END - D]; o = {}; key = {(t["h"], t["t"]): i for i, t in enumerate(T)}; rk = norm.ppf((st.rankdata(out) - .5) / len(out)); w = out > 0
    for c in (0, .1, .2, .4, 1.0):
        G, A = [], []
        for _ in range(1 if c == 1 else 12):
            s = c * rk + (1 - c * c) ** .5 * g.standard_normal(len(rk)); A.append(st.mannwhitneyu(s[w], s[~w]).statistic / (w.sum() * (~w).sum())); lo = s < np.median(s)
            def f(h, Q):
                on = on_signal(Q).astype(float); e = np.diff(np.r_[0, on]); m = 1.
                for i in range(len(Q)):
                    if e[i] == 1: k = key.get((h, Q.index[i])); m = .5 if k is not None and lo[k] else 1.
                    on[i] *= m
                return on
            G.append(P1.gain(a.values, books(p, f)["2015-10-01":END - D].values))
        o[f"link with result {c}"] = dict(auc=np.mean(A), gain=np.mean(G), spread=np.std(G))
    save("d12_ceiling", o)
def d_haki():
    """5 Haki: what would a perfect size forecast be worth, and what do warning days return?"""
    d, K, logit, f, q = R.haki(True); vf = f(K); p = px6(); st_ = vf.first_valid_index(); T = .40; true = q.rv5; o = {}; old = V.leg
    def sig(src):
        def g(h, Q):
            r = pd.Series(np.r_[np.nan, Q.values[1:] / Q.values[:-1] - 1], Q.index); e = np.sqrt((r ** 2).ewm(halflife=20, adjust=False).mean() * 365); n = np.sqrt(src.reindex(Q.index.normalize()).values * 365); return on_signal(Q) * np.nan_to_num(np.where(np.isfinite(n), np.clip(T / n, 0, 1) / np.clip(T / e.values, 0, 1), 1.), nan=1.)
        return g
    z = lambda s: s[st_:"2025-06-20"]; a = z(books(p)); banded = lambda g: keep_band(p, g)
    for nm, s in (("our forecast", vf), ("perfect 5-day foresight", true), ("no volatility sizing at all", None)):
        b = z(banded(sig(s) if s is not None else (lambda h, Q: on_signal(Q) / np.clip(T / np.sqrt((pd.Series(np.r_[np.nan, Q.values[1:] / Q.values[:-1] - 1]) ** 2).ewm(halflife=20, adjust=False).mean().values * ann ** 2), 0, 1) * .6))); r = gain_stats(a, b, a.index); o[nm] = [r["gain"], r["se"], r["per_year"], r["worst_fall"]]
    pn, _, qq = logit(["mom", "vr"], "crash", 5, "x"); th = pn.expanding(100).quantile(.8).shift(1); k = (pn.notna() & th.notna()); hi = pn[k] > th[k]; n5 = (d.l.shift(-5) - d.l).reindex(hi.index) * 100; on = d.on.reindex(hi.index); o["next_5day_return_pct_warning_vs_calm"] = [n5[hi].mean(), n5[~hi].mean()]; o["same_while_trend_on"] = [n5[hi & on].mean(), n5[~hi & on].mean()]; o["warning_right_pct_vs_calm"] = [100 * d.crash.reindex(hi.index)[hi].mean(), 100 * d.crash.reindex(hi.index)[~hi].mean()]
    e = np.sqrt(d.rv.ewm(halflife=20, adjust=False).mean() * 365).reindex(vf.index); o["size_forecast_vs_average"] = dict(days_size_differs_by_over_0_2=100 * float((np.abs(np.clip(T / np.sqrt(vf * 365), 0, .85) - np.clip(T / e, 0, .85))[vf.notna()] > .2).mean())); c = lambda s: float(np.sqrt(np.mean(np.log(np.sqrt(true / s)[vf.notna()]) ** 2))); o["typical_error_of_volatility_pct"] = [100 * c(e ** 2 / 365), 100 * c(vf)]; o["trend_return_vs_volatility_rank_corr"] = float(pd.concat([vf, n5.reindex(vf.index)], axis=1)[d.on.reindex(vf.index)].corr("spearman").iloc[0, 1]); save("d5_haki", o)
def d_plan():
    """6 Shikamaru: forecasts or decisions?"""
    p = px6(); f0 = pd.Timestamp("2017-01-01"); q = p[p.index.hour == 0]; l = np.log(q.values); r = np.r_[0, np.diff(l)]; s = pd.Series(r); v = np.sqrt((s ** 2).ewm(halflife=20, adjust=False).mean()).values; z = np.zeros(len(r)); z[1:] = np.clip(r[1:] / np.maximum(v[:-1], 1e-6), -5, 5); s60 = s.rolling(60).std().values; mom = np.r_[np.full(30, np.nan), l[30:] - l[:-30]] / (v * 30 ** .5); b = np.digitize(np.nan_to_num(mom), [-1, -.3, 0, .3, 1]); o = {}
    for nm, a, c in (("to 2017", "2015-11", "2016-12-31"), ("to 2020", "2015-11", "2019-12-31"), ("after 2020", "2020-01", "2025-06-29")):
        k = np.flatnonzero((q.index >= a) & (q.index <= c)); k = k[k + 1 < len(z)]; mu0 = z[k + 1].mean(); o[nm] = dict(overall=mu0, by_trend_strength={i: [int((b[k] == i).sum()), z[k + 1][b[k] == i].mean(), (z[k + 1][b[k] == i].sum() + 250 * mu0) / ((b[k] == i).sum() + 250)] for i in range(6)})
    o["break_even_daily_edge_for_full_size"] = 4 * .0209; bt = on_signal(q); pl = R.plan_policy(q.values, 0, .0209, q.index, f0); k = np.flatnonzero(np.isfinite(pl[:-1])); o["planner_in_when_trend_off"] = [float(pl[k][~bt[k]].mean()), 100 * float(r[k + 1][~bt[k]].mean() * 365)]; o["planner_in_when_trend_on"] = [float(pl[k][bt[k]].mean()), 100 * float(r[k + 1][bt[k]].mean() * 365)]; save("d6_planner", o)
def d_switch():
    """7 Pokemon: where did switching win and lose, and how late are regimes seen?"""
    p = px6(); b = books(p); g, days, gq = R.gold_long(); q = p[p.index.hour == 0]; on = pd.Series(on_signal(q), q.index); gs = pd.Series(BASE("A0", "gold", gq.values[None])[0] > 0, gq.index).reindex(days).ffill().astype(bool); X = pd.DataFrame(dict(btc=b, gold=g(None, 1))).dropna()["2015-10-01":END - D]; o = {}
    for nm, a, c in (("2015-10 to 2020-06", "2015-10-01", "2020-06-30"), ("2020-07 to 2025-06", "2020-07-01", "2025-06-30")):
        x = X[a:c]; B, G = on.reindex(x.index).values, gs.reindex(x.index - D).values; st4 = {f"BTC {'on' if i else 'off'}, gold {'on' if j else 'off'}": dict(days_pct=100 * ((B == i) & (G == j)).mean(), btc=100 * x.btc[(B == i) & (G == j)].mean() * 365, gold=100 * x.gold[(B == i) & (G == j)].mean() * 365, btc_vol=100 * x.btc[(B == i) & (G == j)].std() * ann, gold_vol=100 * x.gold[(B == i) & (G == j)].std() * ann) for i in (1, 0) for j in (1, 0)}; o[nm] = st4
    ln = lambda s: np.diff(np.flatnonzero(np.r_[True, s[1:] != s[:-1], True])); vb = np.log(q).diff(); hv = (np.sqrt((vb ** 2).ewm(halflife=20, adjust=False).mean()) > vb.rolling(60).std()).values; o["median_days_a_regime_lasts"] = dict(btc_trend=np.median(ln(on.values)), btc_volatility=np.median(ln(hv)), gold_trend=np.median(ln(gs.values))); save("d7_switch", o)
def d_learn():
    """8 Subaru: which patterns could this learner ever find? Planted clue, 6 years, by strength and lifetime."""
    sys.path.insert(0, os.path.join(HERE, "..", "ideal", "v1")); import learner as LR
    Rr = np.nan_to_num(Z.Db.ret_known); Rr = Rr[np.flatnonzero(Rr)[0]:]; n = 6 * 365; zc = norm.isf(.025 / 4); o = {}; g = np.random.default_rng(882)
    for ic in (.03, .05, .10):
        for life in (365, 730, n):
            hit = 0; use = []
            for _ in range(200):
                i = (g.integers(0, len(Rr) - 28, n // 28 + 1)[:, None] + np.arange(28)).ravel()[:n]; y = Rr[i]; rk = norm.ppf((st.rankdata(y) - .5) / n); a = 0 if life == n else g.integers(0, n - life); live = (np.arange(n) >= a) & (np.arange(n) < a + life); rho = 2 * np.sin(np.pi * ic / 6); x = np.where(live, rho * rk + (1 - rho ** 2) ** .5 * g.standard_normal(n), g.standard_normal(n)); found = next((k for k in range(500, n, 30) if LR.nw(x[:k], LR.rank(y[:k]))[1] > zc), None); ok = found is not None and found < a + life; hit += ok; use.append((a + life - found) / life if ok else 0)
            o[f"strength {ic}, lives {'always' if life == n else str(life) + ' days'}"] = dict(found_while_alive_pct=hit / 2, share_of_life_used_pct=100 * np.mean(use))
    r = R.haki(True)[0]; j = r[["k1", "k3", "mom", "vr"]]; f = r.l.shift(-1) - r.l; o["real_clues_next_day_strength"] = {k: float(j[k].corr(f, method="spearman")) for k in j}; o["years_to_prove"] = {ic: (2.5 + .84) ** 2 / ic ** 2 / 365 for ic in (.02, .03, .05, .10)}; save("d8_learner", o)
if __name__ == "__main__": globals()[sys.argv[1]]()
