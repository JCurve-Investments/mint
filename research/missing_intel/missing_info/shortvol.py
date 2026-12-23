"""D1/D2: covered, daily delta-hedged one-month short volatility on real traded Deribit prices (PREREG section 2)."""
import numpy as np, pandas as pd
from common_mi import *
YR = 365 * 86400000.0; H = 3600000

def load(cur):
    m = pd.read_parquet(f"{RAW}/{cur}_monthly.parquet"); n = m.name.str.split("-", expand=True); m["K"] = n[2].astype(float); m["cp"] = n[3]
    m["exp"] = pd.to_datetime(n[1], format="%d%b%y").dt.as_unit("ms").astype("int64") + 8 * H
    S = pd.read_parquet(f"{RAW}/{cur}_1h.parquet").set_index("t").c; S = S[~S.index.duplicated()]
    S = S.reindex(range(int(S.index[0]), int(S.index[-1]) + H, H)).ffill(); m["S"] = S.reindex(m.t).values   # close of the traded hour
    m["v0"] = iv(m.c * m.S, m.S, m.K, (m.exp - m.t - H) / YR, m.cp.values)
    dl = pd.read_csv(f"{RAW}/{cur}_delivery.csv").set_index("date").delivery_price
    return m, S, dl

def funding():
    import sim
    D = sim.Data("btc"); return pd.Series(D.funding_daily, index=pd.to_datetime(D.days))

def cycles(cur, mult=1.0, start="2018-03-30", wing_x=2.0, fund=None, hedge=True, dvol=None):
    m, S, dl = load(cur); out = []; skipped = []; daily = {}
    for key, g in m.groupby("key"):
        if key < start: continue
        t0 = int(pd.Timestamp(key).timestamp() * 1000) + 24 * H; s0 = S.get(t0 - H); ex = int(g.exp.iloc[0]); T = (ex - t0) / YR
        q = g.groupby(["K", "cp"]).apply(lambda x: wmed(x.v0.values, x.v.values), include_groups=False).unstack("cp")
        b = q.dropna(); b = b[np.abs(np.log(b.index.values / s0)) < .05]
        if not len(b): skipped.append((key, "no ATM pair")); continue
        K = b.index[np.argmin(np.abs(np.log(b.index.values / s0)))]
        c, p = b76(s0, K, T, b.loc[K, "C"], "C")[0], b76(s0, K, T, b.loc[K, "P"], "P")[0]; F = K + float(c - p)       # parity forward
        # one ATM vol: the vol that makes call + put at F equal to the traded straddle
        lo, hi = .02, 6.0; st = float(c + p)
        for _ in range(50):
            v = (lo + hi) / 2; lo, hi = (v, hi) if float(b76(F, K, T, v, "C")[0] + b76(F, K, T, v, "P")[0]) < st else (lo, v)
        va = (lo + hi) / 2
        def wing(cp, sgn):
            x = q[cp].dropna() if cp in q else pd.Series(dtype=float); d = (x.index.values - s0) * sgn; tgt = wing_x * st
            for mn in (1.0, 0.6):
                k = d >= mn * st
                if k.any(): j = np.flatnonzero(k)[np.argmin(np.abs(d[k] - tgt))]; return x.index[j], float(x.iloc[j])
            return None
        wc, wp = wing("C", 1), wing("P", -1)
        if wc is None or wp is None: skipped.append((key, "no wing")); continue
        # wing vols were inverted against spot; re-express against F by price
        ks = np.array([K, K, wc[0], wp[0]]); cps = np.array(["C", "P", "C", "P"]); qty = np.array([-1., -1., 1., 1.])
        vw = [float(iv([float(b76(s0, w[0], T, w[1], cp)[0])], [F], [w[0]], [T], np.array([cp]))[0]) for w, cp in ((wc, "C"), (wp, "P"))]
        vw = [x if np.isfinite(x) else w[1] for x, w in zip(vw, (wc, wp))]
        late = key >= "2022"; h_a, h_w = ((.005, .01) if late else (.01, .02)); vm = np.array([va, va, *vw])
        vt = np.maximum(np.array([va - mult * h_a, va - mult * h_a, vw[0] + mult * h_w, vw[1] + mult * h_w]), .02)
        px = b76(F, ks, T, vt, cps)[0]; fee = mult * np.minimum(.0003 * s0, .125 * px).sum(); credit = float(-(qty * px).sum())
        d_exp = pd.Timestamp(ex, unit="ms").strftime("%Y-%m-%d"); ST = float(dl[d_exp]); w = np.where(cps == "C", 1, -1); pay = np.maximum(w * (ST - ks), 0)
        dfee = mult * np.minimum(.00015 * ST, .125 * pay).sum(); opt = credit + float((qty * pay).sum()) - fee - dfee
        # daily hedge at 00:00 UTC on spot, basis carried linearly to zero
        ts = list(range(t0, ex, 24 * H)); pos = 0.; hp = 0.; prev = s0; mark = []; nets = []; hc = 0.; lastv = 0.
        for t in ts:
            s = S[t - H]; tau = (ex - t) / YR; f = s * (1 + (F / s0 - 1) * tau / T)
            hp += pos * (s - prev) - (pos * prev * fund.get(pd.Timestamp(t - 24 * H, unit="ms"), 8e-2 / 365) if fund is not None and t > t0 else 0.)
            val = credit - fee + float((qty * b76(f, ks, tau, vm, cps)[0]).sum())
            dv = None if dvol is None else dvol.get(pd.Timestamp(t, unit="ms").strftime("%Y-%m-%d"))
            val2 = val if dv is None or not np.isfinite(dv) else credit - fee + float((qty * b76(f, ks, tau, np.maximum(vm - va + dv, .05), cps)[0]).sum())
            mark.append(min(val, val2) + (hp - hc if hedge else 0)); nets.append((t, (val + (hp - hc if hedge else 0)) / s0))
            new = -float((qty * b76(f, ks, tau, vm, cps)[1]).sum()); hc += mult * .0008 * abs(new - pos) * s; pos, prev = new, s
        hp += pos * (ST - prev); hc += mult * .0008 * abs(pos) * ST
        tot = opt + (hp - hc if hedge else 0)
        lr = np.log(S.loc[t0 - H:ex - H]).diff().dropna(); rv = float(np.sqrt((lr ** 2).sum() / T))
        rvd = np.log(np.r_[[S[t - H] for t in ts], ST]); rvd = float(np.sqrt((np.diff(rvd) ** 2).sum() / T))
        ml = max(wc[0] - K, K - wp[0]) - credit
        out.append(dict(entry=key, expiry=d_exp, S0=s0, K=K, F=F, Kc=wc[0], Kp=wp[0], iv=va, ivc=vw[0], ivp=vw[1], rv_hourly=rv, rv_daily=rvd, credit=credit / s0, maxloss=ml / s0, ST=ST, opt=opt / s0,
                        hedge=(hp - hc) / s0, pnl=tot / s0, worst_mark=min(mark) / s0, cost=(fee + dfee + hc) / s0)); daily[key] = nets
    return pd.DataFrame(out), skipped, daily
