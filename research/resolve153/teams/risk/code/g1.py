"""Bitcoin and gold apart, and MINT's own risk against its same-average twin; sale books beside MINT with stress. usage: g1.py sizing own sales"""
from common import *
import sizes as SZ
def parts(code, mb, mg, lb=1, lg=2, start=None, **k):
    M = b.mint(); O = {}; ref = max([x.dropna().index[0] for x in (mb, mg) if x is not None] + [b.START])
    for nm, kw in (("btc", dict(mb=mb)), ("gold", dict(mg=mg)), ("both", dict(mb=mb, mg=mg))):
        if kw.get("mb", kw.get("mg")) is None and nm != "both": continue
        r, n = money(**kw, lb=lb, lg=lg, start=start or ref); av = r["average_multiple"]; T = b.multiply(**{q: pd.Series(v, M.index) for q, v in av.items()})[0]; O[nm] = dict(gain=r["eq_pp"], se=r["se"], lo=r["lo"], hi=r["hi"], x2=r["x2cost_pp"], over_twin=r.get("over_twin"), average_multiple=av, risk=mint_risk(n, T[n.index]))
    return O
CAP = {}
def sizing():
    real = FC.money
    def spy(mb=None, mg=None, lb=1, lg=2, start=None, extra=None): CAP["x"] = (mb, mg, lb, lg); return real(mb, mg, lb, lg, start, extra)
    FC.money = spy; FC.save = lambda n, r: r; FC.keep = lambda c, r, n: r; FC.show = lambda *a, **k: None; FC.names = lambda *a: names(("bench",)); R = {}
    for code, f in {"S6-H5": FC.s6, "MAG-EVENT": FC.mag_event, "MAG-POST": FC.mag_post, "HYBD-TYPE": FC.hybd, "V2-M": FC.v2m, "ANT-AFTER": lambda: FC.aft("ANT-AFTER", "surprise"), "VV-AVG": FC.vvavg}.items():
        sys.stdout = open(os.devnull, "w")
        try: f()
        finally: sys.stdout = sys.__stdout__
        mb, mg, lb, lg = CAP["x"]; R[code] = parts(code, mb, mg, lb, lg, b.START); print(code, {k: (round(v["gain"], 2), round(v["se"], 2), {a: round(c, 3) for a, c in v["risk"].items()}) for k, v in R[code].items()}, flush=True)
    for code, mb, mg in (("MI1-E-REGIME", SZ.regime(FC.B, 365), SZ.regime(FC.G, 250)), ("MI1-E-CONF", SZ.conf(FC.B, .40, 365), SZ.conf(FC.G, .12, 252))): R[code] = parts(code, mb, mg, start=b.START); print(code, {k: (round(v["gain"], 2), round(v["se"], 2), {a: round(c, 3) for a, c in v["risk"].items()}) for k, v in R[code].items()}, flush=True)
    sv("sizing", R)
def own():
    """VV-FULL and MI1-E-LEARN rebuilt on Bitcoin and gold with this study's versions."""
    import f2; c = f2.ctx(); R = {}; F = {}
    for nm, d in (("btc", coin("BTC")), ("gold", gold())):
        X = base_x(d); q = c.reindex(c.index.union(d.index)).ffill(limit=4).shift(0).reindex(d.index); Z = X.join(q); Z["ev"] = FC.isev(FC.nxt(d)); lq = np.log(d.qv) if nm == "btc" else np.log(yahoo()[yahoo().m == "GLD"].set_index("date").v.reindex(d.index).astype(float).where(lambda z: z > 0)); Z["vol"] = (lq - lq.rolling(22, min_periods=10).mean()).fillna(0); k = Z.notna().all(axis=1).values; y = target(d)[k]; f0, f1 = wf(X[k], y, step=63), wf(Z[k], y, step=63); r, _ = cmpf(y, f0, f1); F[nm] = mult(f0, f1); R[f"VV-FULL {nm}"] = dict(rec=r, risk=risk_use(d.reindex(y.index), f0, f1))
        y = target(d); X = pd.DataFrame({k: level(d.v.ewm(halflife=k, min_periods=30).mean(), y) for k in (10, 20, 40, 80)}).dropna(); y = y[X.index]; Q = X.apply(lambda f: ql(y, f)).fillna(0); s = Q.shift(1).ewm(halflife=126, min_periods=60).mean(); sm = lambda z: (lambda e: e.div(e.sum(axis=1), axis=0))(np.exp(-(z.sub(z.min(axis=1), axis=0)) * 63)); a, c2 = (X * sm(Q.iloc[:750].mean().to_frame().T).values[0]).sum(axis=1).iloc[752:], (X * sm(s).fillna(.25)).sum(axis=1).iloc[752:]; r, _ = cmpf(y, a, c2); F["L" + nm] = mult(a, c2); R[f"MI1-E-LEARN {nm}"] = dict(rec=r, risk=risk_use(d.reindex(a.index), a, c2))
    R["VV-FULL"] = parts("VV-FULL", F["btc"], F["gold"]); R["MI1-E-LEARN"] = parts("MI1-E-LEARN", F["Lbtc"], F["Lgold"]); sv("own", R); print({k: ({a: (round(v[a]["gain"], 2), round(v[a]["se"], 2), v[a]["risk"]) for a in v} if "btc" in v else {a: v["rec"][a] for a in ("gain", "se", "p")} | {a: v["risk"][a] for a in ("loss_limit_score_gain", "loss_limit_se", "monthly_miss_smaller_by", "monthly_miss_se")}) for k, v in b.clean(R).items()})
def sales():
    import opt as OP
    from f4 import desc
    c1 = lambda s: s.reindex(pd.date_range(s.index[0], "2025-06-30")).fillna(0); R = {}; F = {A: OP.fore(A) for A in OP.VP}
    def day(cm, late=0, ks=("BTC", "ETH")): return c1(pd.concat([OP.daily(OP.day_book(A, .10, -1, cm), (lambda x: (x.iv.shift(late) / OP.gate(A, x, F[A]).shift(late) > 1).astype(float))(OP.day_book(A))) for A in ks], axis=1).mean(axis=1))
    def mon(cm, late=0, ks=("BTC", "ETH")): return c1(pd.concat([OP.pick(A, cm=cm, late=late, hedge=False, veto="skip")[0] for A in ks], axis=1).mean(axis=1))
    for code, f in (("DEAR-OPTIONS", day), ("VO-SELL", mon)):
        r = res.judge(f(0.), f(1.), f(2.), late=f(1., 1)); acc = r.pop("account"); acc.to_frame("r").to_parquet(f"{R_}/acc_{code}.parquet"); R[code] = dict(account=r, alone=desc(f(1.), 365), btc_alone=desc(f(1., 0, ("BTC",)), 365), eth_alone=desc(f(1., 0, ("ETH",)), 365), each={}, worst_single={A: float(OP.day_book(A).r.min() if code == "DEAR-OPTIONS" else OP.month_book(A, hedge=False)[0].pnl.min()) for A in OP.VP}, largest_possible={A: float((lambda x: -(0.11 - x.prem.mean()))(OP.day_book(A)) if code == "DEAR-OPTIONS" else -OP.month_book(A, hedge=False)[0].max_loss.mean()) for A in OP.VP})
        for A in ("BTC", "ETH"): q = res.judge(f(0., 0, (A,)), f(1., 0, (A,)), f(2., 0, (A,))); R[code]["each"][A] = {k: q[k] for k in ("eq_pp", "se", "lo", "hi", "x2cost_pp")}
        m = acc.groupby(acc.index.to_period("M")).sum(); R[code]["account_worst_month"] = [str(m.idxmin()), 100 * float(m.min())]
    sv("sales", R)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
