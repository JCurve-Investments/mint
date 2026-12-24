"""Price rules inside MINT's books. usage: rules.py <group>. Each result: money on MINT, neighbours, other markets, made-up prices, trades."""
from tl import *
B_ = lambda r: (lambda q, h: r(q, on_btc(q)))
G_ = lambda r: (lambda c, h: r(c, gold_on(c)))
def slim(e): return {k: e[k] for k in ("eq_pp", "se", "lo", "hi", "p")}
BASE_T = None
def replay(fb, fg):
    """Poker and Return by Death: MINT's own trades with and without the rule."""
    global BASE_T
    if BASE_T is None: BASE_T = trades()
    N = trades(fb, fg); o = {}
    for a, f in (("btc", fb), ("gold", fg)):
        if f is None: continue
        x, y = BASE_T[BASE_T.half == a].r.values, N[N.half == a].r.values; z = b.expected_value(y); y0 = b.expected_value(x); lose = x <= 0; k = np.argsort(x)[:10]; rest = lose.copy(); rest[k] = False; top = np.argsort(-x)[:max(3, len(x) // 10)]; dd_ = lambda i: (dict(n=int(len(y[i])), change_pct_a_trade=100 * float((y - x)[i].mean()), se=100 * float((y - x)[i].std() / max(len(x[i]), 1) ** .5)) if len(x[i]) else None)
        o["bitcoin" if a == "btc" else "gold"] = dict(rule=z, mint=y0, ten_worst=dd_(k), other_losers=dd_(rest), winners=dd_(~lose), profit_kept_on_best_tenth_pct=100 * float(y[top].sum() / x[top].sum()))
    return o
def full(code, rb, rg, near, lab_assets=("btc",), evid=None, evid_coin=None, segs=SEGS, force=True, start=None, lab_n=150, lab_rule=None, ev=True):
    """rb, rg: fun(c, on) -> f for each half (None = leave as MINT). near: name -> (rb, rg)."""
    fb, fg = B_(rb) if rb else None, G_(rg) if rg else None; r, n = judge(fb, fg, force=force, start=start); r["neighbours"] = {k: eq(account(B_(x) if x else None, G_(y) if y else None, force=force)[0], start=start) for k, (x, y) in near.items()}; r["poker"] = replay(fb, fg); n.to_frame("r").to_parquet(f"{TR}/s_{code}.parquet"); o = dict(real=r)
    if ev: o["forecast"] = evidence(evid or rg or rb, segs, evid_coin or rb, force)
    L = {a: lab((lab_rule or (rb if a == "btc" else rg)), a, lab_n) for a in lab_assets}; o["lab"] = L[lab_assets[0]] | ({"gold": L["gold"]["results"]} if len(L) > 1 else {}); o["lab"]["rule_code"] = "the same rule code as on real prices, on daily bars"; json.dump(b.clean(o), open(f"{HERE}/../out/{code}.json", "w"), indent=1); e = r; f = o.get("forecast", {}); print(code, {k: round(e[k], 2) if e[k] is not None else None for k in ("eq_pp", "se", "lo", "hi", "p", "raw_pp", "x2cost_pp", "late_pp", "without_best_year_pp", "twin_pp", "kept_best_months", "worst_fall_mint", "worst_fall_new") if k in e}, "| near", r["neighbours"], "| halves", {k: (round(v["eq_pp"], 2), round(v["se"], 2)) for k, v in r.get("by_half", {}).items()}, "| hold", r["holding_against_mint"], "\n   | others", {k: round(f[k], 2) for k in ("improvement", "se", "p") if k in f}, [(q["name"], round(q["value"], 2), round(q["se"], 2)) for q in f.get("periods", [])], "\n   | lab", {k: (v["gain"], v["se"]) for k, v in o["lab"]["results"].items()}, "gold", {k: v["gain"] for k, v in o["lab"].get("gold", {}).items()}, flush=True); return o
def both(m, a=0., e=0.): r = rs(m, a, e); return r, r
def manage():
    full("BE-STOP", *both(BE, 1), {"arm .5 M": both(BE, .5), "arm 2 M": both(BE, 2)}, ("btc", "gold"))
    full("REV1-TRAIL", *both(TRAIL, 5), {"3 volatilities": both(TRAIL, 3), "8 volatilities": both(TRAIL, 8)}, ("btc", "gold"))
    full("SCALE1-TIME", *both(HALFT, 10), {"5 decisions": both(HALFT, 5), "20 decisions": both(HALFT, 20)}, ("btc", "gold"))
    full("SCALE1-PROOF", *both(PROOF, 1), {".5 M": both(PROOF, .5), "2 M": both(PROOF, 2)}, ("btc", "gold"))
    full("BEHIND-HALF", *both(BEHIND, .5), {"quarter size": both(BEHIND, .25), "three quarters": both(BEHIND, .75)}, ("btc", "gold"))
EX = {"stop 1 M": (STOP, 1), "stop 2 M": (STOP, 2), "target 1.5 M": (TARGET, 1.5), "target 3 M": (TARGET, 3), "breakeven after 1 M": (BE, 1), "out after 10 decisions": (TIME, 10), "out after 30 decisions": (TIME, 30)}
def exits():
    p, g = data(); sh = lambda x: float(x.mean() / x.std()) if x.std() > 0 else 0.; pick = {}; S_ = {}
    for a, run, lo in (("btc", btc, "2015-07-20"), ("gold", lambda f: gold_gld(f), "2005-10-01")):
        w = B_ if a == "btc" else G_; X = {k: run(w(rs(*v)))[lo:] for k, v in EX.items()}; r = (ref(a)[0] if a == "btc" else gold_gld())[lo:]; pick[a] = {}
        for y in range(2015, 2026):
            t = pd.Timestamp(f"{y}-01-01") - (3 if a == "gold" else 1) * D; h = r[:t]; best = "signal exit"
            if len(h) and (h.index[-1] - h.index[0]).days >= 2 * 365: d = {k: 36500 * (sh(x[:t]) - sh(h)) * h.std() for k, x in X.items()}; k = max(d, key=d.get); best = k if d[k] > 0 else best
            pick[a][y] = best
        S_[a] = X
    def chosen(a):
        def f(c, h):
            on = on_btc(c) if a == "btc" else gold_on(c); o = on.astype(float); yr = c.index.year
            for y, k in pick[a].items():
                if k != "signal exit": z = rs(*EX[k])(c, on); o[yr == y] = z[yr == y]
            return o
        return f
    r, n = judge(chosen("btc"), chosen("gold")); r["exit_chosen_each_year"] = pick; r["neighbours"] = {k: eq(account(B_(rs(*v)), G_(rs(*v)))[0]) for k, v in EX.items()}; r["poker"] = replay(chosen("btc"), chosen("gold")); r["poker_each_exit"] = {k: {h: dict(ev_pct=v_["rule"]["ev_pct"], won=v_["rule"]["won"], best_tenth_kept_pct=v_["profit_kept_on_best_tenth_pct"]) for h, v_ in replay(B_(rs(*v)), G_(rs(*v))).items()} for k, v in EX.items()}; n.to_frame("r").to_parquet(f"{TR}/s_EXITS.parquet")
    E_ = {k: evidence(rs(*v)) for k, v in EX.items()}; k = min(E_, key=lambda k: abs(E_[k]["improvement"] - np.median([e["improvement"] for e in E_.values()]))); f = dict(E_["target 3 M"], measure="each exit alone against the signal exit on other markets, points a year at 10% risk; the headline line is the average of the seven", improvement=float(np.mean([e["improvement"] for e in E_.values()])), se=float(np.mean([e["se"] for e in E_.values()])), each_exit={k: (e["improvement"], e["se"]) for k, e in E_.items()}, periods=[dict(name=q["name"], value=float(np.mean([e["periods"][i]["value"] for e in E_.values()])), se=float(np.mean([e["periods"][i]["se"] for e in E_.values()]))) for i, q in enumerate(E_["target 3 M"]["periods"])]); f["p"] = float(b.st.norm.sf(f["improvement"] / f["se"])); L = {k: lab(rs(*v), "btc", 100) for k, v in EX.items()}; l0 = L["target 3 M"]; l0["each_exit"] = {k: {w: v["gain"] for w, v in x["results"].items()} for k, x in L.items()}; l0["note"] = "results = target 3 M alone; the yearly choice cannot be put in the lab because the lab has no years before it"
    dump("EXITS", dict(real=r, forecast=f, lab=l0))
def signals():
    mom = lambda n: (lambda c, on: (c.values > c.shift(n).values).astype(float))
    ls = lambda n: (lambda c, on: np.where(c.values > c.shift(n).values, 1., 0.))
    for code, n in (("GOLD-MOM1", 21), ("GOLD-MOM3", 63), ("GOLD-MOM12", 252)): full(code, None, mom(n), {f"{int(n * 2 / 3)} sessions": (None, mom(int(n * 2 / 3))), f"{int(n * 1.5)} sessions": (None, mom(int(n * 1.5)))}, ("gold",), evid=mom(n), evid_coin=mom(n), segs=SEGS[:5])
    def d0(c, n):
        """Longer look-backs need prices before July 2015: midnight closes from the bench (Yahoo) are put in front, for the signal only."""
        o = b.rets().btc.fillna(0); z = np.exp(np.log1p(o).cumsum()); z.index = z.index + D; a = z[:c.index[0] - pd.Timedelta(hours=1)]; h = c.index[0]; k = c.iloc[0] / z.asof(h.normalize()); a = a * k; a.index = a.index + pd.Timedelta(hours=int(h.hour)); return pd.concat([a[a.index < h], c]) if isinstance(c.index, pd.DatetimeIndex) and c.index[0] == data()[0][data()[0].index.hour == h.hour].index[0] else c
    def vote(which):
        def f(c, on):
            x = d0(c, 365) if isinstance(c.index, pd.DatetimeIndex) and c.index[0].year == 2015 and len(c) > 3000 else c; V_ = [np.where(x.shift(n).notna(), x > x.shift(n), x > x.shift(30)) for n in which if n]; 
            if 0 in which: m = x.rolling(200).mean(); V_.append(np.where(m.notna(), x.rolling(50).mean() > m, x > x.shift(30)))
            return np.mean(V_, 0).astype(float)[-len(c):]
        return f
    full("TM-BTCOTH", vote((30, 91, 365, 0)), None, {"91 days": (vote((91,)), None), "365 days": (vote((365,)), None), "50/200 average": (vote((0,)), None), "91, 365 and average without 30": (vote((91, 365, 0)), None)}, ("btc",), evid=lambda c, on: np.mean([c.values > c.shift(n).values for n in (21, 63, 252)] + [on], 0).astype(float), evid_coin=vote((30, 91, 365, 0)))
def tide():
    def t(n=20, base=200):
        def f(c, on): m = c.rolling(base).mean(); s = m.shift(n); return np.asarray(on, float) * np.where(s.notna() & (m < s), .5, 1.)
        return f
    full("MARKETS1-TIDE", None, t(), {"10 sessions": (None, t(10)), "40 sessions": (None, t(40)), "Bitcoin half only": (t(), None), "both halves": (t(), t())}, ("gold", "btc"), lab_rule=t(), evid_coin=t())
def quant():
    lam = lambda k: ((lambda c, on: Q.jump(c, False, k)), (lambda q, h: Q.jump(q, True, k)))
    def run(code, fb, fg, near, evf, evc, labf, segs=SEGS):
        r, n = judge(fb, fg); r["neighbours"] = {k: eq(account(x, y)[0]) for k, (x, y) in near.items()}; r["poker"] = replay(fb, fg); n.to_frame("r").to_parquet(f"{TR}/s_{code}.parquet"); dump(code, dict(real=r, forecast=evidence(evf, segs, evc), lab=lab(labf, "btc", 40 if code == "Q2-JUMP" else 150)))
    J = lambda k: (lambda q, h: Q.jump(q, True, k)); K = lambda k: (lambda c, h: Q.jump(c, False, k)); run("Q2-JUMP", J(50.), K(50.), {"penalty 25": (J(25.), K(25.)), "penalty 100": (J(100.), K(100.))}, lambda c, on: Q.jump(c, False), lambda c, on: Q.jump(c, True), lambda c, on: Q.jump(pd.Series(c.values, pd.date_range("2010-01-01", periods=len(c))), True))
    J = lambda k: (lambda q, h: Q.high52(q, True, k)); K = lambda k: (lambda c, h: Q.high52(c, False, k)); run("Q6-HIGH", J(.5), K(.5), {".25": (J(.25), K(.25)), "1": (J(1.), K(1.))}, lambda c, on: Q.high52(c, False), lambda c, on: Q.high52(c, True), lambda c, on: Q.high52(c, True))
if __name__ == "__main__": globals()[sys.argv[1]]()
