#!/usr/bin/env python3
"""VOLOPT-1 study (PREREG_VOLOPT1.md). Development data only: nothing on or after 2025-07-01 is read into a result.
Usage: study.py TRADES_DIR F_BTC.csv F_GOLD.csv GVZ.csv DVOL.csv   (the four CSVs are committed on claude/project-thread-oy4oqu)
Writes out/trades_1d.csv, out/trades_7d.csv, out/results.json."""
import glob, gzip, json, os, sys
import numpy as np, pandas as pd
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/out"
STORE = HERE + "/../timemachine/data/store/"
HOLD = pd.Timestamp("2025-07-01"); RNG = np.random.default_rng(20261222); NB = 10000
MIN = pd.Timedelta(minutes=1); H8 = pd.Timedelta(hours=8)
MODELS = {"MINT": "B2_range_har", "EWMA": "B0_ewma20", "GARCH": "B3_garch", "NEWS": "C7+N"}


# ---------------------------------------------------------------- data
def tape(d):
    c = ["timestamp", "price", "iv", "instrument_name", "index_price", "direction", "amount", "block_trade_id", "combo_id", "liquidation"]
    x = pd.concat([pd.read_parquet(f).reindex(columns=c) for f in sorted(glob.glob(d + "/*.parquet"))], ignore_index=True)
    x["t"] = pd.to_datetime(x.timestamp, unit="ms").astype("datetime64[ns]")
    x = x[x.t < HOLD].sort_values("t", kind="stable")
    index = x.set_index("t").index_price
    x = x[x.block_trade_id.isna() & x.combo_id.isna() & x.liquidation.isna()]
    x = x[(x.t.dt.hour * 60 + x.t.dt.minute).between(8 * 60 + 30, 11 * 60 + 29)]
    p = x.instrument_name.str.extract(r"^BTC-(\d+[A-Z]+\d+)-(\d+)-([CP])$")
    x = x.assign(exp=pd.to_datetime(p[0], format="%d%b%y").astype("datetime64[ns]") + H8, K=p[1].astype(float), cp=p[2]).dropna(subset=["exp"])
    return x[["t", "exp", "K", "cp", "price", "iv", "index_price", "direction"]], index


def tick(p):
    return 0.0001 if p < 0.005 else 0.0005


def leg_cost(p, S, daily, extra):
    """USD cost of one leg besides its printed price: exchange fee, slippage ticks (1 + extra)."""
    return (min(0.0003, 0.125 * p) + tick(p) * (1 + extra)) * S


def delivery_fee(value_btc, S, daily):
    return 0.0 if daily or value_btc <= 0 else min(0.00015, 0.125 * value_btc) * S


# ---------------------------------------------------------------- trade construction
def first_pair(x, side):
    """First moment a call and a put (same strike, |K/S-1|<=1%) have both printed on `side` within 15 minutes."""
    y = x[(x.direction == side) & ((x.K / x.index_price - 1).abs() <= 0.01)]
    last, best = {}, None
    for r in y.itertuples():
        if best is not None and r.t > best[0].t and r.t != best[0].t:
            break
        o = last.get((r.K, "P" if r.cp == "C" else "C"))
        if o is not None and r.t - o.t <= 15 * MIN:
            if best is None or abs(r.K / r.index_price - 1) < abs(best[0].K / best[0].index_price - 1):
                best = (r, o)
        last[(r.K, r.cp)] = r
    return best


def straddle(x, dlv, daily):
    b = first_pair(x, "buy")
    if b is None:
        return None
    r, o = b; S = r.index_price
    prem = r.price * r.index_price + o.price * o.index_price
    c0, c2 = (sum(leg_cost(q.price, q.index_price, daily, e) for q in (r, o)) for e in (0, 2))
    pay = abs(dlv - r.K); dfee = delivery_fee(pay / dlv, dlv, daily)
    T = (r.exp - r.t).total_seconds() / 86400 / 365
    iv = np.mean([r.iv, o.iv]) / 100
    return dict(t=r.t, exp=r.exp, K=r.K, S=S, T=T, iv=iv, prem=prem, cost=prem + c0, cost_s=prem + c2, pay=pay - dfee,
                ret=(pay - dfee) / (prem + c0) - 1, ret_s=(pay - dfee) / (prem + c2) - 1, ret_gross=pay / prem - 1)


def fly(x, dlv, daily):
    b = first_pair(x, "sell")
    if b is None:
        return None
    r, o = b
    cr = r.price * r.index_price + o.price * o.index_price
    w = x[(x.direction == "buy") & ((x.t - r.t).abs() <= 30 * MIN)]
    legs = []
    for cp, sg in (("C", 1), ("P", -1)):
        z = w[(w.cp == cp) & ((w.K - r.K) * sg >= cr)]
        if z.empty:
            return dict(credit=np.nan)
        q = z.iloc[((z.K - r.K - sg * 2 * cr).abs() * 1e6 + (z.t - r.t).abs().dt.total_seconds()).to_numpy().argmin()]
        legs.append(q)
    out = dict(t_f=r.t, K_f=r.K, Kc=legs[0].K, Kp=legs[1].K)
    wing = sum(q.price * q.index_price for q in legs)
    pay = max(0, dlv - legs[0].K) + max(0, legs[1].K - dlv) - abs(dlv - r.K)
    out["atm_net"] = cr - sum(leg_cost(q.price, q.index_price, daily, 0) for q in (r, o))
    for tag, e in (("", 0), ("_s", 2)):
        net = cr - wing - sum(leg_cost(q.price, q.index_price, daily, e) for q in (r, o, *legs))
        risk = max(legs[0].K - r.K, r.K - legs[1].K) - net
        out["credit" + tag], out["risk" + tag], out["fly" + tag] = net, risk, (net + pay) / risk if risk > 0 else np.nan
    return out


def path(index, s):
    """Hourly path from the tape's index price: realised vol, high-low range, delta-hedged P&L of the straddle."""
    g = pd.date_range(s["t"].ceil("h"), s["exp"] - pd.Timedelta(hours=1), freq="h")
    seg = index[s["t"]:s["exp"]]
    px = np.r_[s["S"], index.asof(g).to_numpy(), s["dlv"]]
    ts = [s["t"], *g, s["exp"]]
    lr = np.diff(np.log(px)); rv = np.sqrt((lr ** 2).sum() / s["T"])
    pnl, fee, prev = 0.0, 0.0, 0.0
    for i in range(len(px) - 1):
        tau = (s["exp"] - ts[i]).total_seconds() / 86400 / 365
        v = s["iv"] * np.sqrt(tau); dl = 2 * norm.cdf(np.log(px[i] / s["K"]) / v + v / 2) - 1
        fee += abs(dl - prev) * px[i] * 0.0005; prev = dl
        pnl -= dl * (px[i + 1] - px[i])
    fee += abs(prev) * px[-1] * 0.0005
    return dict(rv=rv, range=(seg.max() - seg.min()), maxexc=max(seg.max() - s["S"], s["S"] - seg.min()),
                dh=(s["pay"] + pnl - fee) / s["cost"] - 1, dh_s=(s["pay"] + pnl - 2 * fee) / s["cost_s"] - 1)


def build(x, index, dlv, F, k, kind):
    rows = []; x = x.assign(day=x.t.dt.normalize()); dte = (x.exp - x.day - H8).dt.days
    x = x[dte == 1] if kind == "1d" else x[dte.between(5, 9)]
    for D, g in x.groupby("day"):
        if kind != "1d":
            e = g.exp.unique(); e = min(e, key=lambda q: (abs((q - D - H8).days - 7), q)); g = g[g.exp == e]
        e = g.exp.iloc[0]
        if e.normalize() >= HOLD or e.normalize() not in dlv.index:
            continue
        px = dlv[e.normalize()]; daily = kind == "1d"
        s = straddle(g, px, daily); f = fly(g, px, daily)
        if s is None:
            rows.append(dict(day=D, skipped=1)); continue
        s["dlv"] = px; r = dict(day=D, skipped=0, dlv=px, **{a: b for a, b in s.items() if a != "dlv"}, **(f or {}))
        if daily:
            r |= path(index, s)
        h = "vol_1d" if daily else "vol_5d"
        for m, c in MODELS.items():
            v = F[h].get((c, D), np.nan)
            r["vol_" + m] = v; r["em_" + m] = k[(m, h)] * v * np.sqrt(s["T"]) * s["S"]
        rows.append(r)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- statistics
def boot(x, b, f=np.mean):
    """Circular block bootstrap. One-sided p for statistic > 0 (centred), 90% CI."""
    x = np.asarray(x, float); n = len(x); obs = float(f(x)); nb = int(np.ceil(n / b)); s = []
    for _ in range(NB // 500):
        i = (RNG.integers(0, n, (500, nb))[:, :, None] + np.arange(b)).reshape(500, -1)[:, :n] % n
        s.append(f(x[i], axis=1) if f is np.mean else np.array([f(x[j]) for j in i]))
    s = np.concatenate(s)
    return dict(n=n, est=obs, p=float((1 + (s - obs >= obs).sum()) / (len(s) + 1)), ci90=[float(q) for q in np.percentile(s, [5, 95])])


def slope(z):
    x, y = z[:, 0], z[:, 1]; x = x - x.mean()
    return float(x @ y / (x @ x))


def port(r, ppy, w=0.02):
    """r = return per day on the 2% risk unit (0 when not trading)."""
    p = w * np.asarray(r, float); eq = np.cumprod(1 + p); dd = (eq / np.maximum.accumulate(np.r_[1, eq])[1:] - 1).min()
    return dict(total_pct=100 * (eq[-1] - 1), sharpe=float(p.mean() / p.std() * np.sqrt(ppy)) if p.std() else 0.0,
                maxdd_pct=float(100 * min(dd, 0)), end_equity=float(1e4 * eq[-1]))


def trades(r):
    r = np.asarray(r, float); s = np.sort(r)
    return dict(n=len(r), mean=float(r.mean()), median=float(np.median(r)), win=float((r > 0).mean()), sd=float(r.std()),
                lose50=float((r < -.5).mean()), lose90=float((r < -.9).mean()), mean_wo_best3=float(s[:-3].mean()) if len(r) > 3 else np.nan) if len(r) else dict(n=0)


def main():
    tr, fb, fg, gvz, dvol = sys.argv[1:6]
    x, index = tape(tr); print("prints in window", len(x), flush=True)
    dlv = pd.read_csv(HERE + "/data/deribit_btc_delivery.csv", parse_dates=["date"]).set_index("date").delivery
    f = pd.read_csv(fb, parse_dates=["date"]); F = {h: f.set_index(["model", "date"])[h] for h in ("vol_1d", "vol_5d", "vol_21d")}
    y = pd.read_csv(STORE + "y_btc.csv.gz"); y.index = pd.to_datetime(y.t.str[:10]); c = np.log(y.close[y.index < HOLD])
    pre = pd.date_range("2020-01-01", "2024-11-20"); k = {}
    for m, cc in MODELS.items():
        for h, n in (("vol_1d", 1), ("vol_5d", 7)):
            v = F[h][cc].reindex(pre); a = (c.shift(-(n - 1)) - c.shift(1)).reindex(pre).abs()  # close D-1 -> close D-1+n; all ends < sample
            a[a.index > pd.Timestamp("2024-11-20") - pd.Timedelta(days=n)] = np.nan
            k[(m, h)] = float((a / (v * np.sqrt(n / 365))).mean())
    R = dict(k={f"{a}|{b}": v for (a, b), v in k.items()}, primary={}, report={}); P = R["primary"]; Q = R["report"]
    d1, d7 = (build(x, index, dlv, F, k, z) for z in ("1d", "7d"))
    d1.to_csv(OUT + "/trades_1d.csv", index=False, float_format="%.6g"); d7.to_csv(OUT + "/trades_7d.csv", index=False, float_format="%.6g")
    for nm, d, b, ppy in (("1d", d1, 5, 365), ("7d", d7, 10, 365)):
        q = Q[nm] = dict(days=len(d), skipped=int(d.skipped.sum())); d = d[d.skipped == 0].reset_index(drop=True)
        q["always_straddle"] = dict(net=trades(d.ret), gross=trades(d.ret_gross), stress=trades(d.ret_s), port=port(d.ret, ppy), boot=boot(d.ret, b))
        z = d.dropna(subset=["fly"]); q["always_fly"] = dict(net=trades(z.fly), stress=trades(z.fly_s), port=port(z.fly, ppy), boot=boot(z.fly, b))
        if nm == "1d":
            q["always_deltahedged"] = dict(net=trades(d.dh), stress=trades(d.dh_s), port=port(d.dh, ppy), boot=boot(d.dh, b))
        q["pricing"] = dict(cost_pct_spot=float((d.cost / d.S).mean()), move_pct_spot=float((d.pay / d.S).mean()), implied=float(d.iv.mean()),
                            cost_over_prem=float((d.cost / d.prem).mean()), **{"em_" + m: float((d["em_" + m] / d.S).mean()) for m in MODELS})
        for m in MODELS:
            e = d["em_" + m]; g = (e > d.cost) & e.notna(); fl = (e < d.atm_net) & d.fly.notna()
            t = q["gate_" + m] = dict(straddle=trades(d.ret[g]), stress=trades(d.ret_s[g]), fly=trades(d.fly[fl]), fly_stress=trades(d.fly_s[fl]),
                                      port_straddle=port(d.ret.where(g, 0), ppy), port_two=port(d.ret.where(g, d.fly.where(fl, 0)), ppy),
                                      corr_move=float(np.corrcoef(*d[["em_" + m, "pay"]].dropna().T.to_numpy())[0, 1]))
            if g.sum() > 10: t["boot"] = boot(d.ret[g], b)
            if nm == "1d":
                t["dh"] = trades(d.dh[g]); t["dh_stress"] = trades(d.dh_s[g]); t["port_dh"] = port(d.dh.where(g, 0), ppy)
        if nm == "7d":
            g = d.em_MINT > d.cost
            P["P6"] = boot(d.ret[g], 10) | dict(stress=float(d.ret_s[g].mean()), wo3=trades(d.ret[g])["mean_wo_best3"]) if g.sum() > 3 else dict(n=int(g.sum()), est=None, p=1.0)
            continue
        gate = {m: d["em_" + m] > d.cost for m in MODELS}; g = gate["MINT"]
        P["P1"] = boot(d.ret[g], 5) | dict(stress=float(d.ret_s[g].mean()), wo3=trades(d.ret[g])["mean_wo_best3"])
        dd = d.ret.where(g, 0) - d.ret.where(gate["EWMA"], 0); P["P2"] = boot(dd, 5) | dict(days_differ=int((g != gate["EWMA"]).sum()))
        o = d.em_NEWS.notna(); dn = (d.ret.where(gate["NEWS"], 0) - d.ret.where(g, 0))[o]; P["P3"] = boot(dn, 5) | dict(days_differ=int((g != gate["NEWS"])[o].sum()))
        fl = (d.em_MINT < d.atm_net) & d.fly.notna(); two = d.ret.where(g, d.fly.where(fl, 0)); tws = d.ret_s.where(g, d.fly_s.where(fl, 0))
        P["P4"] = boot(two, 5) | dict(stress=float(tws.mean()), wo3=float(np.sort(two)[:-3].sum() / len(two)), n_buy=int(g.sum()), n_sell=int(fl.sum()))
        P["P5"] = boot(d.dh[g], 5) | dict(stress=float(d.dh_s[g].mean()), wo3=trades(d.dh[g])["mean_wo_best3"])
        P["P7"] = boot(np.c_[np.log(d.em_MINT / d.cost), d.pay / d.cost], 5, slope)
        P["P8"] = boot(np.c_[np.log(d.vol_MINT / d.iv), d.rv / d.iv], 5, slope)
        q["info"] = {m: dict(P7=boot(z7, 5, slope), P8=boot(z8, 5, slope)) for m in ("EWMA", "GARCH", "NEWS") for w in [d[d["em_" + m].notna()]]
                     for z7, z8 in [(np.c_[np.log(w["em_" + m] / w.cost), w.pay / w.cost], np.c_[np.log(w["vol_" + m] / w.iv), w.rv / w.iv])]}
        rc = lambda a, b_: float(d[[a, b_]].dropna().corr("spearman").iloc[0, 1])
        d["implied_move"] = d.prem
        q["rankcorr"] = {p: {t_: rc(p, t_) for t_ in ("pay", "range", "maxexc", "rv")} for p in ("em_MINT", "em_EWMA", "em_NEWS", "implied_move")}
        q["range_vs_expiry"] = dict(range_over_prem=float((d.range / d.prem).mean()), pay_over_prem=float((d.pay / d.prem).mean()), maxexc_over_prem=float((d.maxexc / d.prem).mean()),
                                    touched_breakeven=float((d.maxexc > d.cost).mean()), finished_beyond=float((d.pay > d.cost).mean()))
        q["by_month"] = d.assign(m=d.day.dt.strftime("%Y-%m")).groupby("m").agg(n=("ret", "size"), straddle=("ret", "mean"), fly=("fly", "mean"), hedged=("dh", "mean")).round(3).to_dict("index")
    # ------------------------------------------------ index level
    dv = pd.read_csv(dvol); dv.index = pd.to_datetime(dv.t.str[:10]); dv = dv.close[dv.index < HOLD] / 100
    lr = c.diff(); rows = []; D = pd.Timestamp("2021-03-26")
    while D + pd.Timedelta(days=30) < HOLD:
        w = lr[D:D + pd.Timedelta(days=29)]; day1 = D - pd.Timedelta(days=1)
        rows.append(dict(day=D, iv=dv.get(day1, np.nan), rv=np.sqrt((w ** 2).mean() * 365), move=abs(w.sum()), **{m: F["vol_21d"].get((cc, D), np.nan) for m, cc in MODELS.items()})); D += pd.Timedelta(days=30)
    ib = pd.DataFrame(rows)
    f = pd.read_csv(fg, parse_dates=["date", "close_date"]); gv = pd.read_csv(gvz, parse_dates=["date"]).set_index("date").close / 100; gv = gv[gv.index < HOLD]
    g = pd.read_csv(STORE + "y_gold_fut_lh.csv.gz"); g.index = pd.to_datetime(g.t.str[:10]); g = np.log(g.close[g.index < HOLD].astype(float)).dropna(); gr = g.diff()
    piv = f.pivot_table(index="close_date", columns="model", values="vol_21d"); rows = []; i = g.index.searchsorted(piv.index[0])
    while i + 21 < len(g):
        d0 = g.index[i]; w = gr.iloc[i + 1:i + 22]; past = gv[gv.index < d0]
        if d0 in piv.index and len(past):
            rows.append(dict(day=d0, iv=past.iloc[-1], rv=np.sqrt((w ** 2).mean() * 252), move=abs(w.sum()), **{m: piv.loc[d0].get(cc, np.nan) for m, cc in MODELS.items()}))
        i += 21
    ig = pd.DataFrame(rows)
    for tag, z, key, n, yr in (("P9", ib, "MINT", 30, 365), ("P10", ig, "EWMA", 21, 252)):
        z["pnl"] = (z.rv ** 2 - z.iv ** 2) / (2 * z.iv) * 100; z["be"] = z.iv * np.sqrt(n / yr) * np.sqrt(2 / np.pi)
        z.to_csv(f"{OUT}/index_{tag}.csv", index=False, float_format="%.6g"); s = z[z[key] > z.iv].pnl
        P[tag] = boot(s, 3) if len(s) > 3 else dict(n=len(s), est=float(s.mean()) if len(s) else None, p=1.0)
        P[tag]["wo3"] = trades(s).get("mean_wo_best3") if len(s) else None
        Q[tag] = dict(windows=len(z), iv=float(z.iv.mean()), rv=float(z.rv.mean()), always=trades(z.pnl), always_boot=boot(z.pnl, 3), move_over_breakeven=float((z.move / z.be).mean()),
                      share_beyond_breakeven=float((z.move > z.be).mean()), gates={m: trades(z.pnl[z[m] > z.iv]) for m in MODELS}, not_gated=trades(z.pnl[~(z[key] > z.iv)]),
                      gap_slope=boot(z[[key, "iv", "rv"]].dropna().pipe(lambda u: np.c_[np.log(u[key] / u.iv), np.log(u.rv / u.iv)]), 3, slope))
    ks = sorted(P, key=lambda a: P[a]["p"]); hi = 0
    for i, a in enumerate(ks):
        hi = max(hi, min(1, P[a]["p"] * (len(ks) - i))); P[a]["holm"] = hi
        P[a]["pass"] = bool(hi < .05 and (P[a].get("stress") or 1) > 0 and (P[a].get("wo3") or 1) > 0)
    json.dump(R, open(OUT + "/results.json", "w"), indent=1, default=float)
    for a in sorted(P, key=lambda s: int(s[1:])): print(a, {u: (round(v, 4) if isinstance(v, float) else v) for u, v in P[a].items()})


if __name__ == "__main__":
    main()
