"""PROFIT-1 dollar ledger. Takes the original engines' own position records, trades real units, and writes down every dollar.
All prices end 30 June 2025 (00:00 UTC on 1 July is the close of that day). Paper only."""
import glob, io, json, zipfile, numpy as np, pandas as pd
A = "/tmp/work/taxcost/audit"; TM = "/home/user/mint/docs/timemachine"; D = pd.Timedelta(days=1); DT = .25 / 365
B = pd.read_parquet(f"{A}/btc6.parquet"); G = pd.read_parquet(f"{A}/gold_day.parquet"); PX = B.px
def hourly():
    f = f"{A}/btc1h.parquet"
    try: return pd.read_parquet(f).p
    except FileNotFoundError: pass
    d = {}
    for x in json.load(open("/tmp/e8/raw/cb.json")):
        t = pd.Timestamp(x[0], unit="s")
        if t < pd.Timestamp("2017-08-17"): d[t + pd.Timedelta(hours=1)] = float(x[4])
    for z in sorted(glob.glob("/tmp/e8/raw/spot/*.zip")):
        z = zipfile.ZipFile(z); a = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 4], dtype=str); a = a[a[0].str.isdigit()].astype(float); s = np.where(a[0] > 1e14, a[0] / 1e6, a[0] / 1e3)
        d.update(dict(zip(pd.to_datetime(s.round(), unit="s") + pd.Timedelta(hours=1), a[4])))
    p = pd.Series(d).sort_index()[:"2025-07-01"]; p = p.reindex(pd.date_range(p.index[0], p.index[-1], freq="h")).ffill(); p.to_frame("p").to_parquet(f); return p
H1 = hourly()
g6 = lambda s: s.reindex(PX.index)                                    # gold values live on 00:00 marks
sess = G[G.dec]; GPX = sess.px * (3348. / G.px.asof(pd.Timestamp("2025-06-27")))     # engine index put back into dollars an ounce
def ewsd(r): v = r.pow(2).ewm(alpha=1 - .5 ** (1 / 20), adjust=False).mean(); return v ** .5
SDG = ewsd(sess.px.pct_change().dropna()); SDB = {h: ewsd(PX[PX.index.hour == h].pct_change().dropna()) for h in (0, 6, 12, 18)}
fund_real = pd.read_csv(f"{A}/costs/binance_funding_daily.csv", index_col=0, parse_dates=True).iloc[:, 0]
def gold_fill(w):                                                      # decided on session m, filled at session m+1 (next known close)
    w = w[G.dec] if len(w) == len(G) else w; return pd.Series(w.shift(1).values, sess.index[-len(w):] if len(w) != len(sess) else sess.index).dropna()
def tm(asset, file, late=0):
    d = json.load(open(f"{TM}/{file}.json"))["days"]; s = pd.Series([x[6] for x in d], pd.to_datetime([x[0] for x in d]) + D * (1 + late)); return s
def books(): return [dict(a="btc", h=h, share=.125, w=B[f"new{h}"].dropna()) for h in (0, 6, 12, 18)]
gnew, gold_ = gold_fill(G["new"]), gold_fill(G["old"])
STRAT = {
 "Original MINT": [dict(a="btc", h=0, share=.5, w=tm("btc", "replay_btc")), dict(a="gold", share=.5, w=None, tm="replay_gold")],
 "Hybrid MINT": [dict(a="btc", h=0, share=.5, w=tm("btc", "replay_hybrid_btc")), dict(a="gold", share=.5, w=None, tm="replay_hybrid_gold")],
 "Basic trend rules": [dict(a="btc", h=0, share=.5, w=B.old0.dropna()), dict(a="gold", share=.5, w=gold_)],
 "Version 1, one decision a day": [dict(a="btc", h=0, share=.5, w=B.new0.dropna()), dict(a="gold", share=.5, w=gnew)],
 "Best MINT (version 1, four parts)": books() + [dict(a="gold", share=.5, w=gnew)],
 "Buy and hold half and half": [dict(a="btc", h=0, share=.5, w=pd.Series(1., PX.index[PX.index.hour == 0])), dict(a="gold", share=.5, w=pd.Series(1., sess.index))]}
PUB = dict(bf=.0005, bs=.0003, bv=.02, gf=.0025, gs=.0007, gv=.02, f_long=.03, f_short=.03, real=0., upkeep=.01, setup=0., ghold=0., tb=1., tbless=0., btc_cash=0.)
STATS = lambda x: dict(cagr=100 * (np.prod(1 + x) ** (365 / len(x)) - 1), arith=36500 * x.mean(), sharpe=x.mean() / x.std() * 365 ** .5, maxdd=100 * float((np.cumprod(1 + x) / np.maximum.accumulate(np.r_[1, np.cumprod(1 + x)])[1:] - 1).min()), vol=100 * x.std() * 365 ** .5)

def ledger(S, start="2020-01-01", end="2025-06-27", c=None, mult=1., slipmult=1., carry=False, rebalance="M", delay=0, miss=0., seed=0, scale=1., orders=True, tax=None, cap0=10000., half=.5):
    """rebalance: M first mark of each month, D daily, None only when a rule trades. delay: Bitcoin orders fill this many hours late. miss: chance an order is missed and retried a day later. tax: function(year_events, state) -> dollars, called each 31 March and at the end."""
    c = PUB | (c or {}); ix = PX.index[(PX.index >= start) & (PX.index <= end)]; px = PX[ix].values; gp = GPX.reindex(ix).ffill(); gp = gp.fillna(GPX.asof(ix[0])).values; ir = G.ir.reindex(ix, method="ffill").values * 365; rng = np.random.default_rng(seed)
    fr = fund_real.reindex(ix.normalize()).ffill().fillna(.03 / 365).values * 365 if c["real"] else None
    late = H1.reindex(ix + pd.Timedelta(hours=delay)).ffill().values if delay else px
    L = []
    for s in S:
        w = s["w"] if s.get("w") is not None else GOLDTM[s["tm"]]; w = w[~w.index.duplicated()].copy() * scale; prev = w[w.index < ix[0]]; live = w.reindex(ix); live.iloc[0] = 0. if pd.isna(live.iloc[0]) else live.iloc[0]
        w = live.ffill().values.copy(); tr = np.r_[True, np.abs(np.diff(w)) > 1e-9]
        if miss:
            i = np.flatnonzero(tr); k = 4
            for j in i[rng.random(len(i)) < miss]: nxt = min(j + k, len(w)); w[j:nxt] = w[j - 1] if j else 0.
            tr = np.r_[True, np.abs(np.diff(w)) > 1e-9]
        sd = (SDB[s["h"]] if s["a"] == "btc" else SDG).reindex(ix, method="ffill").values
        L.append(dict(a=s["a"], share=s["share"], w=w, tr=tr, sd=sd, u=0., avg=0., real=0., lots=[]))
    n = len(ix); cash = cap0; E = np.zeros(n); T = {a: dict(gross=0., buyfee=0., sellfee=0., slip=0., fund=0., interest=0., other=0., rule=0, reb=0, notional=0.) for a in ("btc", "gold")}; O = []; ev = []; taxes = []; first = np.r_[True, ix.month[1:] != ix.month[:-1]]; mid = ix.hour == 0; carry_tot = 0.
    TR = {a: np.zeros(n) for a in T}                                   # running contribution of each asset, dollars
    p0 = dict(btc=px[0], gold=gp[0]); eq0 = cap0
    if carry and c["setup"]: x = c["setup"] * .5 * cap0; cash -= x; T["btc"]["other"] -= x
    for t in range(n):
        p = dict(btc=px[t], gold=gp[t]); val = dict(btc=0., gold=0.)
        for s in L: T[s["a"]]["gross"] += s["u"] * (p[s["a"]] - p0[s["a"]]); val[s["a"]] += s["u"] * p[s["a"]]
        e = cash + val["btc"] + val["gold"]
        if t:                                                          # financing for the six hours just finished, on the positions held through them
            q = .375 * e if carry else 0.; net = val["btc"] - q; f = fr[t - 1] * c["real"] if fr is not None else (c["f_long"] if net > 0 else c["f_short"]); x = -net * f * DT; T["btc"]["fund"] += x; cash += x
            if carry: x = -.5 * e * c["upkeep"] * DT; T["btc"]["other"] += x; cash += x
            else: x = max(half * e - val["btc"], 0) * max(ir[t] - c["tbless"], 0) * c["btc_cash"] * DT; T["btc"]["interest"] += x; cash += x
            x = max(half * e - val["gold"], 0) * max(ir[t] - c["tbless"], 0) * c["tb"] * DT; T["gold"]["interest"] += x; cash += x; x = -abs(val["gold"]) * c["ghold"] * DT; T["gold"]["other"] += x; cash += x; e = cash + val["btc"] + val["gold"]
        if tax is not None and ((mid[t] and ix[t].month == 4 and ix[t].day == 1) or t == n - 1):
            x = tax(ev, L if t == n - 1 else None, p, ix[t], T); taxes.append((str(ix[t])[:10], x)); cash -= x; e -= x; ev = []
        reb = t and ((rebalance == "M" and first[t]) or (rebalance == "D" and mid[t]))
        for s in L:
            if not (s["tr"][t] or reb): continue
            a = s["a"]; b = a == "btc"; w = s["w"][t]; tgt = w * e * s["share"] / p[a]; du = tgt - s["u"]
            if abs(du) * p[a] < .01: continue
            fp = late[t] if b else p[a]; nt = abs(du) * fp; fee = nt * (c["bf"] if b else c["gf"]) * mult; sl = nt * ((c["bs"] + c["bv"] * s["sd"][t]) if b else (c["gs"] + c["gv"] * s["sd"][t])) * mult * slipmult
            T[a]["gross"] += du * (p[a] - fp); cash -= du * fp + fee + sl; T[a]["buyfee" if du > 0 else "sellfee"] -= fee; T[a]["slip"] -= sl; T[a]["rule" if s["tr"][t] else "reb"] += 1; T[a]["notional"] += nt; r = 0.
            q = du                                                      # first in, first out, for realised profit and holding time
            while abs(q) > 1e-15 and s["lots"] and s["lots"][0][0] * q < 0:
                l = s["lots"][0]; k = min(abs(q), abs(l[0])) * np.sign(l[0]); g = k * (fp - l[1]); r += g; ev.append(dict(a=a, gain=g, proceeds=abs(k) * fp, days=(ix[t] - l[2]).days, fee=fee * abs(k / du) + l[3] * abs(k / l[4]))); l[0] -= k; q += k
                if abs(l[0]) < 1e-15: s["lots"].pop(0)
            if abs(q) > 1e-15: s["lots"].append([q, fp, ix[t], fee * abs(q / du), q])
            s["real"] += r; s["u"] = tgt
            if orders: O.append((ix[t], a, s.get("h", ""), "buy" if du > 0 else "sell", du, fp, nt, fee, sl, r, cash, "rule" if s["tr"][t] else "monthly reset"))
        E[t] = cash + sum(s["u"] * p[s["a"]] for s in L); p0 = p
        for a in T: v = T[a]; TR[a][t] = v["gross"] + v["buyfee"] + v["sellfee"] + v["slip"] + v["fund"] + v["interest"] + v["other"]
    q = pd.Series(E, ix); d = q[q.index.hour == 0]; r = d.pct_change().dropna(); st = STATS(r.values); st["maxdd6h"] = 100 * float((q / q.cummax() - 1).min()); real = {a: sum(s["real"] for s in L if s["a"] == a) for a in T}; unreal = {a: sum(sum(l[0] * (p[a] - l[1]) for l in s["lots"]) for s in L if s["a"] == a) for a in T}; pos = {a: sum(s["u"] * p[a] for s in L if s["a"] == a) for a in T}
    yrs = (ix[-1] - ix[0]).days / 365; mean = d.mean(); taxt = sum(x for _, x in taxes)
    chk = cap0 + sum(sum(v[k] for k in ("gross", "buyfee", "sellfee", "slip", "fund", "interest", "other")) for v in T.values()) - taxt - E[-1]; chk2 = sum(real.values()) + sum(unreal.values()) - sum(v["gross"] for v in T.values())
    return dict(end=E[-1], cash=cash, positions=pos, realised=real, unrealised=unreal, items=T, stats=st, turnover={a: T[a]["notional"] / mean / yrs for a in T}, taxes=taxes, tax=taxt, gap_ledger=chk, gap_realised=chk2, years=yrs, daily=d, orders=pd.DataFrame(O, columns="time asset book side units price notional fee slippage realised cash_after reason".split()) if orders else None, contrib=pd.DataFrame(TR, ix), L=L)
GOLDTM = {}
