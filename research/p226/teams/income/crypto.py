"""Carry, funding, minute and news entries on Bitcoin. usage: crypto.py carry park xfund shock news"""
from core import *
import importlib.util
SRC = "/tmp/work/income/src/ee9/research/hybrid/carry/carry2.py"; sp = importlib.util.spec_from_file_location("carry2", SRC); C2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(C2); C2.STORE = os.environ["ENGINE_ROOT"] + "/research/timemachine/data/store"
LOW = .3541951600275804; S0 = pd.Timestamp("2020-07-01"); DAYS = pd.DatetimeIndex(C2.DAYS); DATA = C2.load(); FUND = pd.Series(DATA[4], DAYS).fillna(0); BASIS = (pd.Series(C2.ffill(DATA[0]), DAYS).pct_change() - pd.Series(C2.ffill(DATA[1]), DAYS).pct_change()).fillna(0)
def sleeve(f=1., cut_basis=True, **k):
    # amendment 2: the dated contracts pay the same premium as funding, so the safety factor cuts both; short gaps in a contract's prices take its last price
    D_ = list(DATA); D_[4] = DATA[4] * f; s_ = C2.ffill(DATA[0]); D_[2] = {n: (lambda q: s_ * (1 + (f if cut_basis else 1.) * (q / s_ - 1)))(pd.Series(v).ffill(limit=5).values) for n, v in DATA[2].items()}; r = C2.simulate(tuple(D_), **k); return pd.Series([x["ret"] for x in r], pd.DatetimeIndex([x["date"] for x in r])), r
def mine(f): return (.75 * FUND * f - .01 / 365)[S0:]                                   # MINT's own carry part, on the same funding
def paidbase(): return (M.best + .5 * (mine(1.) - mine(LOW)))[S0:]
def exchange(code, kw, minus=None, **more):
    """MINT with its carry part swapped for the sleeve (or, with `minus`, with the difference of two sleeves added)."""
    def acc(f, cm=1.): x = sleeve(f, cost_mult=cm, **kw)[0]; y = mine(f) if minus is None else sleeve(f, cost_mult=cm, **minus)[0]; return x - y
    a = M.best[S0:]; pb = paidbase(); d, d2, p, p2 = acc(LOW), acc(LOW, 2.), acc(1.), acc(1., 2.); x, r = sleeve(1., **kw); xl, rl = sleeve(LOW, **kw); g = b.gain(pb, pb + .5 * p); y22 = pb.index >= "2022"; ex = x - TB.reindex(x.index).ffill()
    return swap(code, a + .5 * d, a + .5 * d2, start=S0, capital=.375, paid_funding=dict(g, x2cost=b.gain(pb, pb + .5 * p2)["gain"], since_2022=b.gain(pb[y22], (pb + .5 * p)[y22]), by_year={int(k): round(50 * float(v.sum()), 2) for k, v in p.groupby(p.index.year)}), sleeve_pct_a_year=dict(paid=36500 * x.mean(), safety=36500 * xl.mean(), mint_carry_paid=36500 * mine(1.).mean(), mint_carry_safety=36500 * mine(LOW).mean(), tbills=36500 * TB[S0:].mean()), sleeve_above_tbills=alone(ex), in_trade=float(np.mean([q["in_trade"] for q in r])), in_trade_safety=float(np.mean([q["in_trade"] for q in rl])), sleeve_by_year={int(k): round(100 * v.sum(), 2) for k, v in x.groupby(x.index.year)}, **more)
def carry():
    chk = {k: round(36500 * sleeve(1., **v)[0].mean(), 2) for k, v in dict(B0={}, C1=dict(c1=True), CX=dict(c1=True, c2=True, c3=True, c4=True)).items()}; print("reproduced sleeves", chk, "MINT carry part equals ours:", float((M.carry[S0:] - mine(LOW)).abs().max()))
    dr = pd.read_parquet(f"{MY}/deribit.parquet"); dr["d"] = pd.to_datetime(dr.t - 1, unit="ms").dt.normalize(); fd = dr.groupby("d").f.sum()[lambda s: dr.groupby("d").size() >= 20]
    def der(cost=.0054):
        f7 = fd.rolling(7).mean() * 365; on = np.zeros(len(fd)); s = 0
        for i, v in enumerate(f7.values): s = 1 if v > .05 else 0 if v <= 0 else s; on[i] = s
        h = pd.Series(on, fd.index).shift(1).fillna(0); return .75 * (h * fd - h.diff().abs().fillna(0) * cost) - TB.reindex(fd.index).ffill()
    x, _ = sleeve(1.); ex = x - TB.reindex(x.index).ffill(); n, w = b.add_stream(ex); add = b.evaluate(n, capital=w)
    exchange("TM-CARRY", {}, as_an_added_stream=dict(add, note="paid funding, above T-bills"), deribit_2019_2025=alone(der()), deribit_before_july_2020=36500 * float(der()[:"2020-06-30"].mean()), reproduced=chk); u = b.add_stream(ex, cap=1.); print("added stream", add["eq_pp"], add["se"], w, "at most 1x money", b.gain(M.best[u[0].index], u[0])["gain"])
    exchange("CARRY-K1K4", dict(c1=True, c3=True, c4=True), each_part_against_original={k: dict(paid=36500 * float((sleeve(1., **v)[0] - sleeve(1.)[0]).mean()), safety=36500 * float((sleeve(LOW, **v)[0] - sleeve(LOW)[0]).mean())) for k, v in dict(switch_less=dict(c1=True), cash_interest=dict(c3=True), resting_orders=dict(c4=True)).items()})
    exchange("CARRY-K2", dict(c1=True, c2=True), minus=dict(c1=True), premium_not_cut=b.gain(M.best[S0:], M.best[S0:] + .5 * (sleeve(LOW, False, c1=True, c2=True)[0].fillna(0) - sleeve(LOW, c1=True)[0]))); exchange("CARRY-K5", dict(c1=True, c2=True, c3=True, c4=True))
    h = M.h_btc[S0:]; f = FUND[S0:]; new = M.best[S0:] + .5 * h * (.03 / 365 - f * LOW); pb = paidbase(); newp = pb + .5 * h * (.03 / 365 - f); nocarry = M.best[S0:] - .5 * M.carry[S0:]; tb = TB[S0:]; y = f.index.year
    swap("CARRY-K8", new, start=S0, one_book_on_paid_funding_against_mint_as_reported=b.gain(M.best[S0:], newp), capital=.375, paid_funding=b.gain(pb, newp), held_share=float(h.mean()), funding_while_held_pct=36500 * float((f * h).sum() / h.sum()), funding_all_days_pct=36500 * float(f.mean()), what_carry_adds_already=dict(safety_vs_idle_cash=b.gain(nocarry, M.best[S0:]), safety_vs_tbills=b.gain(nocarry + .5 * .75 * tb, M.best[S0:]), paid_vs_tbills=b.gain(nocarry + .5 * .75 * tb, pb), paid_vs_tbills_since_2022=b.gain((nocarry + .5 * .75 * tb)["2022":], pb["2022":])), paid_carry_minus_tbills_by_year={int(k): round(float(v), 2) for k, v in (100 * (.75 * f - .01 / 365 - .75 * tb)).groupby(y).sum().items()})
    d = json.load(open(f"{RES}/CARRY-K8.json")); print(json.dumps({k: d[k] for k in ("one_book_on_paid_funding_against_mint_as_reported", "paid_funding", "funding_while_held_pct", "funding_all_days_pct", "what_carry_adds_already", "paid_carry_minus_tbills_by_year")}))
    for c in ("TM-CARRY", "CARRY-K1K4", "CARRY-K2", "CARRY-K5"): d = json.load(open(f"{RES}/{c}.json")); print(c, "paid", {k: d["paid_funding"][k] for k in ("gain", "se", "x2cost")}, d["paid_funding"]["since_2022"]["gain"], d["sleeve_pct_a_year"], "in trade", d["in_trade"], d["in_trade_safety"], d.get("each_part_against_original"), (d.get("deribit_2019_2025") or {}).get("sharpe"), (d.get("deribit_2019_2025") or {}).get("by_year"))
def park():
    tb = TB.reindex(DAYS).ffill(); sun = pd.Series(DAYS.dayofweek == 6, DAYS)
    def f(low, edge=0., look=7, cm=1., late=0): fb = FUND * low; on = (.75 * fb.rolling(look).mean() * 365 > tb * 365 + edge).astype(float).where(sun).ffill().fillna(0); h = on.shift(1 + late).fillna(0); return (h * (.75 * (fb + BASIS) - .01 / 365) + (1 - h) * tb - h.diff().abs().fillna(0) * .75 * .0015 * cm)[S0:], h[S0:]
    a = M.best[S0:]; pb = paidbase(); g = lambda **k: a + .5 * (f(LOW, **k)[0] - mine(LOW)); G = lambda **k: b.gain(pb, pb + .5 * (f(1., **k)[0] - mine(1.))); cash = a + .5 * (tb[S0:] - mine(LOW)); part = a + .5 * (tb[S0:] * .75 - mine(LOW)); x, h = f(LOW); xp, hp = f(1.)
    swap("FUNDING-PARK", g(), g(cm=2), g(late=1), start=S0, capital=.375, paid_funding=dict(G(), late=G(late=1)["gain"], x2cost=G(cm=2)["gain"]), neighbours={"beat T-bills by 2 points": b.gain(a, g(edge=.02))["gain"], "last 14 days": b.gain(a, g(look=14))["gain"], "last 30 days": b.gain(a, g(look=30))["gain"]}, time_in_funding=dict(safety=float(h.mean()), paid=float(hp.mean())), just_tbills_always=b.gain(a, cash), park_against_tbills_always=dict(safety=b.gain(cash, g()), paid=b.gain(pb + .5 * (tb[S0:] - mine(1.)), pb + .5 * (xp - mine(1.)))))
    d = json.load(open(f"{RES}/FUNDING-PARK.json")); print(json.dumps({k: d[k] for k in ("paid_funding", "neighbours", "time_in_funding", "just_tbills_always", "park_against_tbills_always")}))
def xfund():
    dr = pd.read_parquet(f"{MY}/deribit.parquet"); dr["d"] = pd.to_datetime(dr.t - 1, unit="ms").dt.normalize(); fd = dr.groupby("d").f.sum()[lambda s: dr.groupby("d").size() >= 20]; X = pd.DataFrame(dict(a=FUND["2020-01-02":], d=fd)).dropna(); spr = X.a - X.d; tb = TB.reindex(X.index).ffill()
    def f(hi=.10, lo=.02, look=7, cm=1., late=0, bills=True):
        t = spr.rolling(look).mean() * 365; S = np.zeros(len(t)); s = 0.
        for i, x in enumerate(t.values):
            if np.isnan(x): continue
            if s == 0 and abs(x) > hi: s = float(np.sign(x))
            elif s != 0 and (abs(x) < lo or np.sign(x) != s): s = 0.
            S[i] = s
        p = pd.Series(S, X.index).shift(1 + late).fillna(0); return p * spr - .002 * cm * p.diff().abs().fillna(0) - (p != 0) * tb * bills, p
    x, p = f(); T_ = []; e = (p != p.shift()).cumsum(); T_ = [float(v.sum()) for k, v in x.groupby(e) if p[v.index[0]] != 0]
    stream("FG-XFUND", x, f(cm=2)[0], f(late=1)[0], neighbours=near({"in at 5%": f(.05)[0], "in at 20%": f(.2)[0], "14 days": f(look=14)[0], "before costs": f(cm=0)[0]}), time_in_trade=float((p != 0).mean()), gap_by_year={int(k): round(36500 * float(v), 2) for k, v in spr.abs().groupby(spr.index.year).mean().items()}, poker=b.expected_value(T_), since_2023=alone(x["2023":]))
def minutes():
    m = pd.read_parquet(f"{RAW}/t3/btc1m.parquet"); g = np.arange(m.t.iloc[0], 1751328000 // 60); p = pd.Series(m.c.values, m.t.values).reindex(g).ffill(limit=30); return g, p.values
def shock():
    t, p = minutes(); l = np.log(p); r = np.diff(l, prepend=np.nan); r = np.nan_to_num(r); c2 = np.cumsum(r * r); W = 1440; var = np.full(len(p), np.nan); var[W:] = (c2[W:] - c2[:-W]) / W
    def tr(k=15, q=4., H=240, sgn=-1, lag=1, cost=.001, rest=False):
        s = np.full(len(p), np.nan); s[k:] = np.sqrt(var[:-k] * k); z = np.full(len(p), np.nan); z[k:] = (l[k:] - l[:-k]) / s[k:]; cand = np.flatnonzero(np.abs(np.nan_to_num(z)) > q); busy = -1; R = []
        for i in cand:
            if i <= busy or i + lag + H >= len(p): continue
            d = sgn * np.sign(z[i]); j = i + lag; e = p[j]; c = 2 * cost
            if rest:                                                     # order left at the price of the signal minute; filled only if the market trades through it within 15 minutes
                w = p[i + 1:i + 16]; hit = np.flatnonzero((w < p[i] * (1 - 1e-4)) if d > 0 else (w > p[i] * (1 + 1e-4)))
                if not len(hit): continue
                j = i + 1 + hit[0]; e = p[i]; c = .0002 + .0005
            x = p[j + H]; busy = j + H
            if np.isfinite(x) and np.isfinite(e): R.append((t[j + H], d * (x / e - 1) - c, z[i]))
        return pd.DataFrame(R, columns=["t", "r", "z"])
    day = lambda T: T.groupby(pd.to_datetime(T.t * 60, unit="s").dt.normalize()).r.sum().reindex(pd.date_range("2019-11-03", "2025-06-30")).fillna(0); T = tr(); d_ = pd.to_datetime(T.t * 60, unit="s"); gross = T.r + .002; F = tstat(gross.values, d_.dt.to_period("M").values); per = [dict(name=n, **(lambda q: dict(value=100 * q["mean"], se=100 * q["se"], n=q["n"]))(tstat(gross[(d_ >= a) & (d_ < z)].values, d_[(d_ >= a) & (d_ < z)].dt.to_period("M").values))) for n, a, z in (("2019-21", "2019", "2022"), ("2022-23", "2022", "2024"), ("2024-25", "2024", "2026"))]
    N = {}; big = {}
    for nm, k in {"5 minutes": dict(k=5), "60 minutes": dict(k=60), "3 sigma": dict(q=3.), "6 sigma": dict(q=6.), "hold 1 h": dict(H=60), "hold 24 h": dict(H=1440), "follow instead of fade": dict(sgn=1), "resting orders, fade": dict(rest=True), "resting orders, follow": dict(rest=True, sgn=1), "before costs": dict(cost=0.)}.items(): q = tr(**k); N[nm] = day(q); big[nm] = b.expected_value(q.r)
    stream("S3-SHOCK", day(T), day(tr(cost=.002)), day(tr(lag=61)), neighbours=near(N), poker=b.expected_value(T.r), poker_of_versions=big, fresh_years_2019_2023=alone(day(T)[:"2023-12-31"]), forecast=dict(link=100 * F["mean"], se=100 * F["se"], p=F["p"], n=F["n"], unit="% a trade before costs, fading", periods=per)); print(F, per, {k: (v["ev_pct"], v["ev_se_pct"]) for k, v in big.items()})
def news():
    sys.path.insert(0, "/home/user/mint"); import predict as P, re
    fac = json.load(open("/home/user/mint/factors.json")); fac = fac if isinstance(fac, list) else fac.get("factors", fac); fac = {f["id"]: f for f in fac} if isinstance(fac, list) else fac
    a = pd.read_parquet("/mnt/project-files/news_test/news_cd.parquet")[["t", "title"]]; c = pd.read_parquet("/mnt/project-files/news_test/news_cd_part2.parquet")[["t", "title"]]; a["t"] = pd.to_datetime(a.t, utc=True).dt.tz_localize(None); c["t"] = pd.to_datetime(c.t).dt.tz_localize(None) if pd.to_datetime(c.t).dt.tz is not None else pd.to_datetime(c.t); d = pd.concat([a, c]).dropna().drop_duplicates("title"); d = d[(d.t < END) & (d.t >= "2019-11-03")].sort_values("t"); KW = {k: [w.lower() for w in fac[k]["keywords"]] for k in ("B1", "B2", "B4")}; coin = re.compile(r"\b(bitcoin|btc|crypto\w*)\b", re.I)
    def call(x):
        lo = " " + x.lower() + " "
        for k in ("B2", "B4", "B1"):
            if any(re.search(r"\b" + re.escape(w), lo) for w in KW[k]):
                s = P.predict(k, x, "Bitcoin")["direction"]
                if s != "unclear": return 1 if s == "up" else -1
        return 0
    d = d[d.title.str.contains(coin)]; d["f"] = [call(x) for x in d.title]; print("headlines", len(d), "with a call", int((d.f != 0).sum()), "share up", float((d.f > 0).sum() / (d.f != 0).sum())); d = d[d.f != 0]; t, p = minutes(); l = np.log(p); r = np.nan_to_num(np.diff(l, prepend=np.nan)); c2 = np.cumsum(r * r); i = ((d.t - pd.Timestamp(0)) // pd.Timedelta(minutes=1)).values - t[0]; d["i"] = i
    def ev(lag=60, cut=.25, hold=1440, side="against", f=None):
        q = d[(d.i > 1500) & (d.i + lag + hold + 5 < len(p))]; j = q.i.values + lag; sd = np.sqrt(c2[j - lag] - c2[np.maximum(j - lag - 1440, 0)]); mv = l[j] - l[j - lag]; f_ = q.f.values; k = np.abs(mv) > cut * sd; k &= (np.sign(mv) != f_) if side == "against" else (np.sign(mv) == f_); q, j, f_ = q[k], j[k], f_[k]; keep = []; last = -9e9
        for n, x in enumerate(j):
            if x - last >= 360: keep.append(n); last = x
        j, f_ = j[keep], f_[keep]; y = f_ * (p[j + 1 + hold] / p[j + 1] - 1); return pd.DataFrame(dict(j=j, t=pd.to_datetime((t[0] + j) * 60, unit="s"), f=f_, y=y)).dropna()
    def day(E, cost=.001, hold=1440):
        o = pd.Series(0., pd.date_range("2019-11-05", "2025-06-30")); busy = -1
        for e in E.itertuples():
            if e.j <= busy: continue
            busy = e.j + hold; a_, z_ = e.j + 1, e.j + 1 + hold; mid = ((t[0] + a_) // 1440 + 1) * 1440 - t[0]; o[e.t.normalize()] += e.f * (p[mid] / p[a_] - 1) - cost; q = e.t.normalize() + D
            if q in o.index: o[q] += e.f * (p[z_] / p[mid] - 1) - cost
        return o
    E, W = ev(), ev(side="with"); acc = lambda E: tstat((E.y > 0).astype(float).values, E.t.dt.to_period("M").values); A, B_ = acc(E), acc(W); g = np.random.default_rng(5); base = float(np.mean([(E.f.values * np.sign(p[np.clip(E.j.values + s + 1441, 0, len(p) - 1)] / p[np.clip(E.j.values + s + 1, 0, len(p) - 1)] - 1) > 0).mean() for s in g.integers(10080, 43200, 200) * g.choice([-1, 1], 200)])); ret = tstat(E.y.values, E.t.dt.to_period("M").values); per = [dict(name=n, value=100 * float((q.y > 0).mean()) - 50, se=100 * acc(q)["se"], n=len(q)) for n, q in (("2019-21", E[E.t < "2022"]), ("2022-23", E[(E.t >= "2022") & (E.t < "2024")]), ("2024-25", E[E.t >= "2024"]))]
    F = dict(link=100 * A["mean"] - 50, se=100 * A["se"], p=float(st.norm.sf((A["mean"] - .5) / A["se"])), n=A["n"], unit="points above 50% right", right_pct=100 * A["mean"], right_when_going_with_the_move_pct=100 * B_["mean"], n_with=B_["n"], same_calls_at_other_times_pct=100 * base, average_24h_result_pct=100 * ret["mean"], average_se=100 * ret["se"], calls_up_share=float((E.f > 0).mean()), periods=per)
    fade = E.assign(f=E.f); stream("NEWS-FADE71", day(E), day(E, .002), day(ev(lag=120)), forecast=F, neighbours=near({"no cut": day(ev(cut=0.)), "cut .5": day(ev(cut=.5)), "seen after 15 minutes": day(ev(lag=15)), "going with the move": day(W), "before costs": day(E, 0.)}), poker=b.expected_value(E.y - .002)); print(F)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
