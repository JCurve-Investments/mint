"""Version 1 against today's MINT: test worlds (opened once), shocks, real history."""
import json, os, sys, datetime as dt
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import v1 as V, sim
F, W0 = V.F, V.W0
Db, Dg = F.history(); WK = {"recent": V.weeks(Db, Dg, sim.DEV[0]), "full": V.weeks(Db, Dg)}
LOW = .03 / (WK["recent"]["fb"].mean() * 365)
TRY = int(os.environ.get("TRY", 1)); RULE = {1: "A5", 2: "A0", 3: "A0"}[TRY]; SEED = {1: (9001, 9002, 9003), 2: (9101, 9102, 9103), 3: (9201, 9202, 9203)}[TRY]; OUT = {1: "final.json", 2: "final_try2.json", 3: "final_try3.json"}[TRY]; NEW = V.NEWC | ({"cap": .85} if TRY == 3 else {})
MODELS = {"today": ("A0", V.OLDC, 1.0), "v1": (RULE, NEW, 1.0), "today_low": ("A0", V.OLDC, None), "v1_low": (RULE, NEW, None)}

def run(P, m, low, cm=1.0, **k):
    r, c, s = MODELS[m]; return V.account(P, r, cm, low if s is None else s, **c, **k)

def job(a):
    src, nm = a; W = WK[src]; low = .03 / (W["fb"].mean() * 365)
    P = V.world(W, nm, 4000, {"recent": SEED[0], "full": SEED[1]}[src]); cm = 2.0 if nm == "costs x2" else 1.0
    return src, nm, {m: V.stats(run(P, m, low, cm)) for m in MODELS}

def shocks():
    n = 2000; P0 = V.world(WK["recent"], "as history", n, SEED[2]); ar = np.arange(n); out = {}
    for m in ("today", "v1_low"):
        A = run(P0, m, LOW); ex = .5 * A["Hb"] + .5 * np.c_[np.zeros(n), A["Hg"][:, :-1]]; ok = np.zeros_like(ex, bool); ok[:, W0 + 5:W0 + 300] = P0["dg"][:, W0 + 6:W0 + 301]
        s = np.where(ok, ex, -1).argmax(1) + 1; T = ex.shape[1]; t = np.arange(T)[None]; out[m] = {}
        for nm, b0, g0, bd, gd, fr, fu in (("Bitcoin -40% overnight", -.4, 0, 0, 0, 0, 0), ("Bitcoin -30%, gold -10%", -.3, -.1, 0, 0, 0, 0), ("Bad news, keeps falling", -.1, -.04, -.01, -.004, 0, 0),
                                       ("Bad news, orders blocked 5 days", -.1, -.04, -.01, -.004, 5, 0), ("Bitcoin funding 100%/yr, 30 days", 0, 0, 0, 0, 0, 1)):
            P = {k: v.copy() for k, v in P0.items()}
            P["rb"][ar, s] = (1 + P["rb"][ar, s]) * (1 + b0) - 1; P["rg"][ar, s] = (1 + P["rg"][ar, s]) * (1 + g0) - 1
            af = (t > s[:, None]) & (t <= (s + 20)[:, None]); P["rb"] += af * bd; P["rg"] += af * gd * P["dg"]
            if fu: P["fb"] = np.where((t >= s[:, None]) & (t < (s + 30)[:, None]), 1 / 365 / (LOW if m == "v1_low" else 1), P["fb"])
            x = run(P, m, LOW, freeze=((t >= s[:, None]) & (t < (s + fr)[:, None])) if fr else None)["acc"]
            rel = np.cumprod(1 + x, 1); win = (t >= s[:, None]) & (t <= np.minimum(s + 30, T - 1)[:, None])
            v = np.minimum(np.where(win, rel, np.inf).min(1) / rel[ar, s - 1] - 1, 0); out[m][nm] = [round(100 * float(q), 1) for q in np.percentile(v, [50, 5])]
    return out

def real():
    import pit
    one = lambda W: {k: v.reshape(1, -1) for k, v in W.items()}
    P = one(WK["full"]); k = next(i for i, d in enumerate(Db.days) if i > 5 and d.weekday() == 0); days = np.array(Db.days[k:k + P["rb"].shape[1]]); R = {}
    low = LOW
    for m in MODELS:
        for cm in (1.0, 2.0):
            A = run(P, m, low, cm); 
            for lab, a, b in (("2020-25", dt.date(2020, 1, 1), dt.date(2025, 6, 30)), ("2015-19", dt.date(2015, 7, 1), dt.date(2019, 12, 31))):
                i = (days >= a) & (days <= b); x = A["acc"][0][i]; r = dict(cagr=100 * (np.prod(1 + x) ** (365 / len(x)) - 1), dd=100 * F.maxdd(x[None])[0], sharpe=x.mean() / x.std() * 365 ** .5)
                eps = []; tot = float(np.log1p(x).sum())
                for h, p, lag in ((A["Hb"][0], A["b"][0], 1), (A["Hg"][0], A["g"][0], 2)):
                    on = (h > 1e-9) & i; ch = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); l = np.r_[0, np.cumsum(np.log1p(.5 * p))]
                    eps += [float(l[min(e + lag, len(p))] - l[min(s + lag, len(p))]) for s, e in zip(ch[::2], ch[1::2])]
                e = np.sort(eps)[::-1]; r |= dict(trades=len(e), top3_share=100 * e[:3].sum() / tot, total_without_top3=100 * (np.exp(tot - e[:3].sum()) - 1), win=100 * float((e > 0).mean()), drag=100 * float((A["cost"] - A["fund"])[0][i].sum() / (i.sum() / 365)))
                if cm == 1:
                    for a_, h, q, dec in (("btc", A["Hb"][0], P["rb"][0], P["db"][0]), ("gold", A["Hg"][0], P["rg"][0], P["dg"][0])):
                        hl = np.r_[0, h[:-1]] if a_ == "btc" else np.r_[0, 0, h[:-2]]; f = i & (hl < 1e-9); r[a_ + "_cash_day_market_ann"] = 100 * float(q[f].mean() * 365); r[a_ + "_cash_days"] = 100 * float(f.sum() / i.sum()); r["tbill_" + a_] = 100 * float((P["ir"][0][f].mean()) * 365 + .0025)
                R[f"{m} {lab} cost x{int(cm)}"] = {k_: round(float(v_), 1 if k_ != "sharpe" else 2) for k_, v_ in r.items()}
    return R

if __name__ == "__main__":
    R = {"recent": {}, "full": {}}
    with Pool(4) as p:
        s = p.apply_async(shocks); h = p.apply_async(real)
        for src, nm, v in p.imap_unordered(job, [(a, b) for a in ("recent", "full") for b in V.ECON]): R[src][nm] = v
        R["shocks"], R["real"] = s.get(), h.get()
    json.dump(R, open(f"{HERE}/out/{OUT}", "w"), indent=1)
    for src in ("recent", "full"):
        print(src, "median | within20 | drag:", list(MODELS))
        for nm in V.ECON: print(f"  {nm:26s}", *[f"{R[src][nm][m]['median']:6.1f}" for m in MODELS], "|", *[R[src][nm][m]["within20"] for m in MODELS], "|", *[R[src][nm][m]["drag"] for m in MODELS], "| cash%", *[R[src][nm][m]["beat_cash"] for m in MODELS])
    print(json.dumps(R["shocks"], indent=0))
    for k, v in R["real"].items(): print(k, v)
