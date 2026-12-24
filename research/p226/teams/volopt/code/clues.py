"""Option clues for Bitcoin's size and direction. usage (run8.sh): clues.py <names>. Clues dated by the day whose END makes them known."""
import sys; sys.path.insert(0, "/home/user/wt/e8/research/eight")
from vl import *
B, E = coin("BTC"), coin("ETH"); pt = lambda s: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()}
def keep(code, o, n): n.to_frame("r").to_parquet(f"{OUT}/{code}.parquet"); save(code, o); print("##", code); show(o["real"]); print({k: v for k, v in b.clean(o).items() if k != "real"}, flush=True)
def sk(A): s = pd.read_csv(f"{VR}/skew_{A}.csv", index_col=0, parse_dates=True); s.index = s.index - D; return s.asfreq("D")          # row = day that ends at the reading
def iv1(A):
    if A == "BTC": s = pd.read_csv(f"{b.RAW}/btc_atm_iv_1d.csv", index_col=0, parse_dates=True).iloc[:, 0]; s.index = s.index - D
    else: import opt; x = opt.day_book("ETH", 0, 1); s = pd.Series(x.iv.values, x.index - 2 * D)
    return s[~s.index.duplicated()].sort_index().asfreq("D")
def pair(d, X0, X1, h): y = target(d, h).reindex(X0.index); k = X1.notna().all(axis=1) & X0.notna().all(axis=1); return y[k], wf(X0[k], y[k], h), wf(X1[k], y[k], h)
CUT = ("2022-01-01", "2024-01-01")
# ------------------------------------------------------------------ size of moves
def btcopt():
    O = {}
    for A, d in (("BTC", B), ("ETH", E)):
        X = base_x(d); a = 2 * np.log(sk(A).atm.ffill(limit=3).reindex(d.index)); y, f0, f1 = pair(d, X, X.assign(iv=a), 5); O[A] = cmpf(y, f0, f1, CUT)[0]
        v = np.log(d.qv); y2, g0, g1 = pair(d, X, X.assign(q=v - v.rolling(22).mean()), 5); O[A + "_volume"] = cmpf(y2, g0, g1, ("2018-01-01", "2022-01-01"))[0]
        if A == "BTC": m = mult(f0, f1); U = risk_use(d, f0, f1)
    real, n = money(m, None); keep("MAG-BTCOPT", dict(rec=O["BTC"], real=real, others=O, risk=U), n)
def oneday():
    O = {}; h6 = {}
    for A, d in (("BTC", B), ("ETH", E)):
        wk = (d.index + D).dayofweek; X = base_x(d).assign(sa=(wk == 5) * 1., su=(wk == 6) * 1.); a = 2 * np.log(iv1(A).ffill(limit=2).reindex(d.index)); y, f0, f1 = pair(d, X, X.assign(iv=a), 1); O[A] = cmpf(y, f0, f1, CUT)[0]
        v = np.log(hourly(A).c).diff() ** 2; l6 = np.log(v.rolling(6).sum() + 1e-9); l6 = l6[l6.index.hour == 0]; l6.index = l6.index - D; X6 = X.assign(l6=l6.reindex(d.index)); k = a.notna(); y6, g0, g1 = pair(d, X6[k], X6[k].assign(iv=a[k]), 1); O[A + "_base_knows_last_6_hours"] = cmpf(y6, g0, g1, CUT)[0]
        e = ewma(d); j = f0.dropna().index; mv = d.v.shift(-1); O[A + "_rank_links"] = {nm: float(s.reindex(j).corr(mv.reindex(j), "spearman")) for nm, s in dict(today=e, plain_model=f0, option_price=a, both=f1).items()}
        yy = O[A + "_against_MINT_today"] = cmpf(y, level(e.reindex(y.index), y), f1, CUT)[0]
        if A == "BTC": m = mult(f0, f1); U = risk_use(d.reindex(y.index), f0, f1); mt = mult(e.reindex(y.index), f1)
    real, n = money(m, None); full = money(mt, None)[0]; keep("VO-1DAY", dict(rec=O["BTC"], real=real, others=O, risk=U, whole_forecast_in_place_of_todays={k: full[k] for k in ("eq_pp", "se", "lo", "hi", "x2cost_pp", "worst_fall_new")}), n)
# ------------------------------------------------------------------ direction
def record(z, late=0, cm=1., r=None, cost=None): r = b.rets()["btc"] if r is None else r; q = z.dropna(); return b._direction(q, r.reindex(q.index).fillna(0), b.COST["btc"] if cost is None else cost, late, cm)
def dirmoney(z): f = lambda l, c: b.add_stream(record(z, l, c)[0]); n, w = f(0, 1.); return b.evaluate(n, x2=f(0, 2.)[0], late=f(1, 1.)[0], turnover=record(z)[1] * w, capital=w), n
def alone(s): m = mean_se(s, 60); return dict(per_year_pct=36500 * m["gain"], se=36500 * m["se"], p=m["p"], n=m["n"], sharpe=b.sharpe(s))
def hits(z, r): k = (z != 0) & z.notna() & r.notna(); h = (np.sign(z[k]) == np.sign(r[k])); up = (r[k] > 0).mean(); base = float((np.sign(z[k]) > 0).mean() * up + (np.sign(z[k]) < 0).mean() * (1 - up)); return dict(calls=int(k.sum()), hit=float(h.mean()), chance_level=base, se=float((.25 / k.sum()) ** .5))
def dirh4():
    a = sk("BTC").atm.ffill(limit=3).reindex(B.index); x = a ** 2 - B.v.rolling(30).mean() * 365; z = b.standard(x.dropna().asfreq("D")); s = np.sqrt(ewma(B)); y = (B.r.shift(-1) / s).reindex(z.index); L = b.link(z, y, L=20); per = [dict(name=n, **{k: v for k, v in b.link(z[u:w], y[u:w], L=20).items() if k in ("link", "se", "n")}) for n, u, w in (("2019-2021", "2019", "2021"), ("2022-2025", "2022", "2025"))]; h20 = b.link(z, (B.r.rolling(20).sum().shift(-20) / s).reindex(z.index), L=60); real, n = dirmoney(z)
    O = {}; S = {}
    for m in IV:
        if m == "GLD": continue
        d = anymkt(m); i = implied(m).reindex(d.index).ffill(limit=3).shift(1); q = i ** 2 - d.v.rolling(21).mean() * 252; c = b.standard(q.dropna(), 252, 90); u = np.sqrt(ewma(d)); k = b.link(c, (d.r.shift(-1) / u).reindex(c.index), L=20); O[m] = [k["link"], k["se"]]; S[m] = (c.clip(-2.5, 2.5) * (d.r.shift(-1) / u).reindex(c.index)).dropna()
    p = mean_se(pd.DataFrame(S).mean(axis=1).dropna(), 60); e = E.r.shift(-1) / np.sqrt(ewma(E)); a2 = sk("ETH").atm.ffill(limit=3).reindex(E.index); z2 = b.standard((a2 ** 2 - E.v.rolling(30).mean() * 365).dropna().asfreq("D"))
    keep("DIR-H4", dict(rec=dict(link=L, periods=per), real=real, alone=alone(record(z)[0]), hits=hits(z, B.r.shift(-1).reindex(z.index)), next_20_days=h20, ethereum=b.link(z2, e.reindex(z2.index), L=20), index_markets=dict(average_product=p, positive=sum(v[0] > 0 for v in O.values()), markets=len(O), each=O), lab=b.lab_clue("direction", "btc", 1, 10, link_measured=L["link"])), n)
# ------------------------------------------------------------------ dealers
def gex(A):
    f = f"{OUT}/gex_{A}.csv"
    if os.path.exists(f): return pd.read_csv(f, index_col=0, parse_dates=True)
    from opt import bs
    L = []
    for g in sorted(glob.glob("/tmp/work/volopt/tar/trades/*.parquet" if A == "BTC" else f"{VR}/tape_ETH/*.parquet")): x = pd.read_parquet(g, columns=["timestamp", "instrument_name", "direction", "amount", "iv", "index_price"]); L.append(x)
    x = pd.concat(L); x["t"] = pd.to_datetime(x.timestamp, unit="ms"); assert x.t.max() < END; x["s"] = np.where(x.direction == "buy", 1., -1.) * x.amount; x = x.sort_values("t"); u = pd.Series(x.instrument_name.unique()); p = u.str.split("-", expand=True); I = pd.DataFrame(dict(e=pd.to_datetime(p[1], format="%d%b%y") + pd.Timedelta(hours=8), k=pd.to_numeric(p[2].str.replace("d", ".")), cp=p[3])).set_index(pd.Index(list(u))); R = []
    for T in pd.date_range(x.t.min().normalize() + 29 * D, END - D):
        w = x[(x.t >= T - 28 * D) & (x.t < T)]; l = w[w.t >= T - D]
        if not len(l): continue
        S = l.index_price.iloc[-1]; q = I.loc[w.instrument_name.unique()].copy(); q["pos"] = w.groupby("instrument_name").s.sum(); q["iv"] = l.groupby("instrument_name").iv.last() / 100; q["tau"] = (q.e - T) / pd.Timedelta(days=365); q = q[(q.tau > 0) & (q.tau <= 35 / 365)]
        for e, g in q.groupby("e"):
            h = g[g.iv > 0]
            if len(h): j = g.index[~(g.iv > 0)]; q.loc[j, "iv"] = [h.iv.iloc[np.abs(h.k.values - k).argmin()] for k in g.k[j]]
        q = q[q.iv > 0]; sd = q.iv * np.sqrt(q.tau); d1 = np.log(S / q.k) / sd + sd / 2; ga = np.exp(-d1 ** 2 / 2) / (2 * np.pi) ** .5 / (S * sd) * S * .01; R.append((T - D, float((-q.pos * ga).sum()), float((q.pos.abs() * ga).sum()), len(q)))
    r = pd.DataFrame(R, columns=["d", "gex", "gross", "n"]).set_index("d"); r.to_csv(f); return r
def optdir():
    Z, S, S2, SL, H, V, C = {}, {}, {}, {}, {}, {}, {}
    for A, d in (("BTC", B), ("ETH", E)):
        g = gex(A); z = (-np.sign(g.gex) * np.sign(d.r.reindex(g.index))).asfreq("D"); Z[A] = z; r = np.expm1(d.r); f = lambda l=0, c=1., z=z, r=r: record(z, l, c, r)[0]
        # the size needs 20 days of past returns: give the book the older prices too
        zz = z.reindex(pd.date_range(z.index[0] - 60 * D, z.index[-1])).fillna(0); f = lambda l=0, c=1., zz=zz, r=r: record(zz, l, c, r)[0][z.index[0]:]; S[A], S2[A], SL[A] = f(), f(0, 2.), f(1); y = d.r.shift(-1).reindex(z.index); H[A] = hits(z, y); C[A] = b.link(z, y / np.sqrt(ewma(d)).reindex(z.index), L=10); y5 = np.log(d.v.shift(-1) / d.v.rolling(22).mean()).reindex(g.index); V[A] = b.link(-g.gex / g.gross, y5, L=20); V[A + "_share_dealers_long"] = float((g.gex > 0).mean())
    both = lambda q: pd.concat(q, axis=1).mean(axis=1); s = both(S); add_ = lambda q: b.add_stream(both(q))[0]; n, w = b.add_stream(s); real = b.evaluate(n, x2=add_(S2), late=add_(SL), capital=w)
    zz = pd.concat([Z["BTC"], Z["ETH"]]); yy = pd.concat([(d.r.shift(-1) / np.sqrt(ewma(d))).reindex(Z[A].index) for A, d in (("BTC", B), ("ETH", E))]); pr_ = (pd.concat([Z["BTC"] * yy[:len(Z["BTC"])].values, Z["ETH"] * yy[len(Z["BTC"]):].values], axis=1).mean(axis=1)).dropna(); m = mean_se(pr_, 10)
    keep("OPT-DIR", dict(rec=dict(link=dict(link=m["gain"], se=m["se"], p=m["p"], n=m["n"]), periods=[dict(name=A, value=C[A]["link"], se=C[A]["se"]) for A in C]), real=real, alone=alone(s), each={A: alone(S[A]) for A in S}, hits=H, short_dealers_and_next_day_volatility=V, lab=b.lab_clue("direction", "btc", 1, 1, markets=2, link_measured=m["gain"])), n)
# ------------------------------------------------------------------ poker
def poker():
    import lib, run
    A, Ac, _, _ = lib.scores(); M = b.mint(); h = M.h_btc; s = A.reindex(M.index); m = pd.Series(1., M.index); lv = 0.; st_ = []          # s: score at the midnight that starts day d
    for d in M.index:
        if not h[d] > 1e-9: lv = 0.; continue
        if lv == 0: lv = .5 if s[d] < 0 else 1.; st_.append((d, s[d]))
        elif lv == .5 and not s[d] < 0: lv = 1.
        m[d] = lv
    mb = m.copy(); mb.index = mb.index - D; a = A.first_valid_index().normalize() + D; real, n = money(mb, None, start=a); l = np.log(hourly("BTC").c); z = A.reindex(l.index[l.index.hour == 0]).dropna(); sd = (np.sqrt(ewma(B) * 5)); sd.index = sd.index + D; y5 = ((l.shift(-120) - l).reindex(z.index) / sd.reindex(z.index)).dropna(); L = b.link(z.reindex(y5.index), y5, L=30); on = (h > 1e-9).reindex(y5.index).fillna(False); Lon = b.link(z.reindex(y5.index)[on], y5[on], L=30); per = [dict(name=nm, **{k: v for k, v in b.link(z.reindex(y5.index)[u:w], y5[u:w], L=30).items() if k in ("link", "se", "n")}) for nm, u, w in (("2019-2021", "2019", "2021"), ("2022-2025", "2022", "2025"))]
    each = {c: [b.link(Ac[c].reindex(y5.index), y5, L=30)[k] for k in ("link", "se")] for c in Ac}; tr = []; ix = [d for d, _ in st_]
    for d, q in st_:
        if d < a or not np.isfinite(q): continue
        k = M.index.get_loc(d); e = k
        while e < len(h) and h.iloc[e] > 1e-9: e += 1
        tr.append((q, float(M.btc.iloc[k:e].sum())))
    q, t = np.array(tr).T; keep("POKER-BTC", dict(rec=dict(link=L, periods=per), while_holding=Lon, real=real, each_clue=each, trades=dict(score_low=b.expected_value(t[q < 0]), score_high=b.expected_value(t[q >= 0]), link=b.link(q, t, L=5)), lab=b.lab_clue("size", "btc", 5, 10, link_measured=L["link"])), n)
def breakouts(l, since="2019-06-01"):
    sd = l.diff().rolling(720).std() * 24 ** .5; O = []
    for d in (5, 10, 20):
        hi = l > l.shift(1).rolling(24 * d).max(); last = -10 ** 9; end = -1; h = 12 * d
        for i in np.flatnonzero(hi.values):
            if i - last >= h and i >= end and i + h < len(l) and l.index[i] >= pd.Timestamp(since): O.append((l.index[i], d, float(np.clip((l.iloc[i + h] - l.iloc[i]) / (sd.iloc[i] * (d / 2) ** .5), -5, 5)))); end = i + h
            last = i
    return pd.DataFrame(O, columns=["t", "d", "y"]).dropna().sort_values("t").reset_index(drop=True)
def loyo(e, M, past=False):
    """past False: the frozen recipe (each year scored by a model of the other years, 20 days apart). past True: only earlier events."""
    from sklearn.linear_model import LogisticRegression
    y, P = e.y.values, np.full(len(e), np.nan); yr = e.t.dt.year.values
    for k in np.unique(yr):
        te = yr == k; lo, hi = e.t[te].min() - 20 * D, e.t[te].max() + 20 * D; tr = ((e.t < lo) if past else ~((e.t >= lo) & (e.t <= hi))).values
        if tr.sum() < 60: continue
        mu, sg = M[tr].mean(0), M[tr].std(0) + 1e-9; m = LogisticRegression(C=.1, max_iter=1000).fit((M[tr] - mu) / sg, y[tr] > 0); w = m.decision_function((M[tr] - mu) / sg); P[te] = (m.decision_function((M[te] - mu) / sg) - w.mean()) / (w.std() + 1e-9)
    return P
def poktrue():
    import lib; from scipy.stats import mannwhitneyu
    _, A, _, C = lib.scores(); X = pd.concat([A, C], axis=1); auc = lambda P, y: float(mannwhitneyu(P[y > 0], P[y <= 0]).statistic / ((y > 0).sum() * (y <= 0).sum()))
    e = breakouts(np.log(hourly("BTC").c["2017-08-18":])); F = X.reindex(e.t).reset_index(drop=True); kn = F.notna().sum(axis=1); F = F.fillna(0); a, bb, q, x = F["skew level"], F["spot buying"], F["open interest growth (-)"], F["liquidations (-)"]; F["p1"], F["p2"], F["p3"], F["p4"] = a * bb, bb * q, x * q, F["exchange inflow (-)"] * bb; k = kn >= 3; e, F = e[k].reset_index(drop=True), F[k]
    P, Pp = loyo(e, F.values), loyo(e, F.values, True); L = b.link(P, e.y, L=20); per = [dict(name=nm, **{k: v for k, v in b.link(P[w], e.y[w], L=15).items() if k in ("link", "se", "n")}) for nm, w in (("2019-2021", (e.t < "2022").values), ("2022-2025", (e.t >= "2022").values))]; f = np.isfinite(Pp); Lp = b.link(Pp[f], e.y[f], L=20)
    def size(P):
        z = pd.DataFrame(0., pd.date_range("2019-06-01", END - D), ["s", "n"])
        for t, d, p in zip(e.t, e.d, P):
            if np.isfinite(p): j = z.index[(z.index >= t.floor("D") - (D if t == t.floor("D") else 0 * D)) & (z.index < t.floor("D") + int(np.ceil(d / 2)) * D)]; z.loc[j, "s"] += np.clip(p, -2.5, 2.5); z.loc[j, "n"] += 1
        return (z.s / z.n.where(z.n > 0)).fillna(0)
    m = lambda P: pd.Series(b.policy(size(P).values, "size"), size(P).index); real, n = money(m(P), None); rp = money(m(Pp), None, start=e.t[f].min().floor("D"))[0]
    s = hourly("ETH"); import zipfile; Q = []
    for g in sorted(glob.glob(f"{b.RAW}/coins/ETH/*.zip")): z = zipfile.ZipFile(g); u = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str, usecols=[0, 5, 9]); Q.append(u[u[0].str.isdigit()].astype(float))
    u = pd.concat(Q); t = np.where(u[0] > 1e14, u[0] / 1000, u[0]); u.index = pd.to_datetime(t, unit="ms") + pd.Timedelta(hours=1); u = u[~u.index.duplicated()].sort_index(); ro = lambda c: u[c].rolling(24, min_periods=20).sum(); w = pd.read_csv(f"{VR}/skew_ETH.csv", index_col=0, parse_dates=True).rr.dropna(); w = w.clip(-1, 1); wf_ = w.reindex(pd.date_range(w.index[0], w.index[-1])).ffill(limit=3); XE = pd.DataFrame({"skew level": lib.hourly(lib.z90(w), 3), "skew change": lib.hourly(lib.z90((wf_ - wf_.shift(5)).dropna()), 3), "spot buying": lib.hourly(lib.z90((ro(9) / ro(5)).dropna()), 1)})
    ee = breakouts(np.log(s.c.dropna())); G = XE.reindex(ee.t).reset_index(drop=True); k = G.notna().all(axis=1); ee, G = ee[k].reset_index(drop=True), G[k].reset_index(drop=True); G["p1"] = G["skew level"] * G["spot buying"]; PE = loyo(ee, G.values); LE = b.link(PE, ee.y, L=20)
    from sklearn.linear_model import LogisticRegression
    cols = list(G); T = F[cols].values; mu, sg = T.mean(0), T.std(0) + 1e-9; cl = LogisticRegression(C=.1, max_iter=1000).fit((T - mu) / sg, e.y > 0); LT = b.link(cl.decision_function((G.values - mu) / sg), ee.y, L=20); dv = 1 / LE["se"] ** 2, 1 / L["se"] ** 2; pool_ = (LE["link"] * dv[0] + L["link"] * dv[1]) / sum(dv)
    keep("POKER-TRUE", dict(rec=dict(link=L, periods=per + [dict(name="Ethereum", value=LE["link"], se=LE["se"])]), auc=auc(P, e.y.values), kept_going=float((e.y > 0).mean()), fitted_on_the_past_only=dict(link=Lp, money={k: rp[k] for k in ("eq_pp", "se", "lo", "hi")}), ethereum=dict(own_fit=LE, auc=auc(PE, ee.y.values), bitcoin_fit=LT), both_coins=dict(link=pool_, se=sum(dv) ** -.5), real=real, lab=b.lab_clue("size", "btc", 5, 5, active=float((size(P) != 0).mean()), link_measured=L["link"])), n)
# ------------------------------------------------------------------ haki
def setup(A):
    import run
    if A == "ETH":
        run.kl = lambda kind: hourly("ETH")["2019-01-01":]; q = pd.read_csv(f"{VR}/skew_ETH.csv", index_col=0, parse_dates=True); run.skew = lambda: q; i = iv1("ETH"); i.index = i.index + D; run.iv1d = lambda: i
    return run.haki(True)
def haki():
    Q = {}
    for A in ("BTC", "ETH"):
        d, K, logit, f, q = setup(A)
        for c, a in (("HAKI-DIR", (["mom", "r5"], "up5", 5, "x")), ("HAKI-CONT", (["mom", "vr"], "up10", 10, "x", "on"))):
            pn, pb, w = logit(*a); Y = w[a[1]]; ll = lambda P: -(Y * np.log(P) + (1 - Y) * np.log(1 - P)); x = (ll(pb) - ll(pn)).dropna(); r = mean_se(x, 60); r["periods"] = [dict(name=nm, value=mean_se(x[u:v], 60)["gain"], se=mean_se(x[u:v], 60)["se"]) for nm, u, v in (("2020-2022", "2020", "2022"), ("2023-2025", "2023", "2025"))]; k = pn.notna(); g = lambda P: float(st.mannwhitneyu(P[k & (Y == 1)], P[k & (Y == 0)]).statistic / ((k & (Y == 1)).sum() * (k & (Y == 0)).sum())); e = (pn - pb).dropna(); h = a[2]; fw = ((d.l.shift(-h) - d.l) / (np.sqrt(d.rv.rolling(20).mean()) * h ** .5)).reindex(e.index); L = b.link(e, fw, L=60); z = (e / e.expanding(60).std().shift(1)).clip(-2.5, 2.5).dropna(); z.index = z.index - D; Q[c, A] = dict(rec=r, auc=[g(pb), g(pn)], link=L, z=z)
    for c, fmt, h in (("HAKI-DIR", "direction", 5), ("HAKI-CONT", "size", 10)):
        z = Q[c, "BTC"]["z"].asfreq("D").fillna(0); real, n = dirmoney(z) if fmt == "direction" else money(pd.Series(b.policy(z.values, "size"), z.index), None); keep(c, dict(rec=Q[c, "BTC"]["rec"] | dict(link=Q[c, "BTC"]["link"]), auc=Q[c, "BTC"]["auc"], ethereum={k: v for k, v in Q[c, "ETH"].items() if k != "z"}, real=real, lab=b.lab_clue(fmt, "btc", h, 10, link_measured=Q[c, "BTC"]["link"]["link"])), n)
# ------------------------------------------------------------------ other uses, chosen after looking
def uses():
    import lib; O = {}; a = sk("BTC").atm.ffill(limit=3).reindex(B.index); z = b.standard((a ** 2 - B.v.rolling(30).mean() * 365).dropna().asfreq("D")); sc = lib.scores()[0]; sc = sc[sc.index.hour == 0].dropna(); sc.index = sc.index - D; sc = b.standard(sc.asfreq("D")); d, K, logit, f, q = setup("BTC"); H = {}
    for c, a_ in (("HAKI-DIR", (["mom", "r5"], "up5", 5, "x")), ("HAKI-CONT", (["mom", "vr"], "up10", 10, "x", "on"))): pn, pb, _ = logit(*a_); e = (pn - pb).dropna(); e = (e / e.expanding(60).std().shift(1)).dropna(); e.index = e.index - D; H[c] = e.asfreq("D").fillna(0)
    for c, z_ in {"DIR-H4": z, "POKER-BTC": sc, **H}.items():
        O[c] = {}
        for u in ("direction", "size", "filter", "derisk", "boost"): r = b.apply_clue(z_, "btc", u); O[c][u] = [round(r[k], 2) for k in ("eq_pp", "se", "x2cost_pp")]
    # DIR-H4 in many markets at once: Bitcoin, Ethereum and the 17 index markets, each at the same small risk; index markets act a day later still
    P, P2 = {}, {}; ez = b.standard((sk("ETH").atm.ffill(limit=3).reindex(E.index) ** 2 - E.v.rolling(30).mean() * 365).dropna().asfreq("D")); er = np.expm1(E.r)
    for m, x, r, c, l in [("BTC", z, b.rets()["btc"], b.COST["btc"], 0), ("ETH", ez, er, b.COST["btc"], 0)]: P[m], P2[m] = (b._direction(x.dropna(), r.reindex(x.dropna().index).fillna(0), c, l, k)[0] for k in (1., 2.))
    for m in IV:
        if m == "GLD": continue
        g = anymkt(m); i = implied(m).reindex(g.index).ffill(limit=3).shift(1); x = b.standard((i ** 2 - g.v.rolling(21).mean() * 252).dropna(), 252, 90).dropna(); P[m], P2[m] = (b._direction(x, np.expm1(g.r).reindex(x.index), b.COST["gold"], 1, k)[0] for k in (1., 2.))
    av = lambda P: pd.DataFrame(P).reindex(pd.date_range("2011-06-01", END - D)).fillna(0).mean(axis=1); s, s2 = av(P), av(P2); n, w = b.add_stream(s); r = b.evaluate(n, x2=b.add_stream(s2)[0], capital=w); show(r); O["DIR-H4 in 19 markets"] = dict(alone=alone(s), real=r); n.to_frame("r").to_parquet(f"{OUT}/DIR-H4-many.parquet"); print(b.clean(O)); save("uses", O)
def bluff():
    """The one large number among the 20 other uses: Bitcoin half out while the bluff score is far below its own past. Checks chosen after looking."""
    import lib; A, Ac, _, _ = lib.scores(); O = {}
    def dly(x): x = x[x.index.hour == 0].dropna(); x.index = x.index - D; return b.standard(x.asfreq("D"))
    z = dly(A); r = b.apply_clue(z, "btc", "filter"); O["record"] = {k: r[k] for k in ("eq_pp", "se", "lo", "hi", "twin_pp", "x2cost_pp", "late_pp", "without_best_year_pp", "by_year", "average_multiple", "worst_fall_mint", "worst_fall_new", "kept_best_months", "p") if k in r}
    O["each_clue"] = {c: [round(b.apply_clue(dly(Ac[c]), "btc", "filter")[k], 2) for k in ("eq_pp", "se")] for c in Ac}; O["cut_points"] = {}
    for c in (-.5, -.7, -1., -1.3): n, _ = b.multiply(mb=pd.Series(np.where(z < c, 0., 1.), z.index).shift(1)); O["cut_points"][c] = [round(b.evaluate(n, start=z.dropna().index[0])[k], 2) for k in ("eq_pp", "se")]
    h = b.mint().h_btc; y = (B.r.shift(-1) / np.sqrt(ewma(B))).reindex(z.index); on = (h.shift(-1).reindex(z.index) > 0); q = z.notna() & y.notna()
    O["next_day_low_against_rest"] = {n: b.clean(dict(low=float(y[k & (z < -.84)].mean()), rest=float(y[k & (z >= -.84)].mean()), days_low=int((k & (z < -.84)).sum()), t=float(st.ttest_ind(y[k & (z < -.84)], y[k & (z >= -.84)], equal_var=False)[0]))) for n, k in (("all days", q), ("while MINT holds", q & on), ("2019-2021", q & on & (z.index < "2022")), ("2022-2025", q & on & (z.index >= "2022")))}
    c = lib.kl("spot"); w = pd.read_csv(f"{VR}/skew_ETH.csv", index_col=0, parse_dates=True).rr.dropna().clip(-1, 1); f = w.asfreq("D").ffill(limit=3); import zipfile; Q = []
    for g in sorted(glob.glob(f"{b.RAW}/coins/ETH/*.zip")): k = zipfile.ZipFile(g); u = pd.read_csv(k.open(k.namelist()[0]), header=None, dtype=str, usecols=[0, 5, 9]); Q.append(u[u[0].str.isdigit()].astype(float))
    u = pd.concat(Q); u.index = pd.to_datetime(np.where(u[0] > 1e14, u[0] / 1000, u[0]), unit="ms") + pd.Timedelta(hours=1); u = u[~u.index.duplicated()].sort_index(); R = lambda x: x.rolling(24, min_periods=20).sum()
    X = pd.DataFrame({"skew level": lib.hourly(lib.z90(w), 3), "skew change": lib.hourly(lib.z90((f - f.shift(5)).dropna()), 3)}); ze = dly(X.mean(axis=1).where(X.notna().sum(axis=1) >= 2)); ye = (E.r.shift(-1) / np.sqrt(ewma(E))).reindex(ze.index); tr = (E.c > E.c.shift(30)).reindex(ze.index).fillna(False); k = ze.notna() & ye.notna()
    O["ethereum_two_skew_clues"] = {n: b.clean(dict(low=float(ye[j & (ze < -.84)].mean()), rest=float(ye[j & (ze >= -.84)].mean()), days_low=int((j & (ze < -.84)).sum()), t=float(st.ttest_ind(ye[j & (ze < -.84)], ye[j & (ze >= -.84)], equal_var=False)[0]))) for n, j in (("all days", k), ("while it rises over 30 days", k & tr))}
    print(json.dumps(b.clean(O), indent=0)); save("bluff", O)
def gaps():
    import lib; c = lib.kl("spot").c; l = np.log(c); f = np.log(hourly("BTC").c["2017-08-18":]); print("missing hours", int(c["2019-06":].isna().sum()), "breakouts old", len(breakouts(l)), "gaps filled", len(breakouts(f)))
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
