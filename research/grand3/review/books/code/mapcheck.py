"""Own account calculation for the smallbook map, written from PLAN.md: 3,000 histories of 5.5 years, whole months drawn, numpy only, own random numbers. Reads only their daily series. usage: python3 -B mapcheck.py"""
import json, numpy as np, pandas as pd, os
H = os.path.dirname(os.path.abspath(__file__)); SB = f"{H}/../../../smallbook/out/"; S = pd.read_csv(SB + "series.csv", index_col=0, parse_dates=True); U = pd.read_csv(SB + "thin_usdc_daily.csv", index_col=0, parse_dates=True)["2024-07":"2025-06"]; C = json.load(open(SB + "events_cash.json")); B, N = 3000, 2008; g = np.random.default_rng(77)
def months(ix):
    k = ix.year * 12 + ix.month; u = np.unique(k); W = [np.flatnonzero(k == x) for x in u]; I = np.empty((B, N), int); F = np.zeros((B, N), bool)
    for b in range(B):
        n = 0
        while n < N: w = W[g.integers(len(W))]; e = min(N, n + len(w)); I[b, n:e] = w[:e - n]; F[b, n] = True; n = e
    return I, F
I, NEW = months(S.index); Y = S["2024-07":"2025-06"]; J, _ = months(Y.index); K, _ = months(U.index); FULL = C["forecast 10000"]["usd"]; tri = lambda a, m, z: g.triangular(a, m, z, B)
mu, E, kc, kt = tri(4, 14, 24), tri(0, 1000, 5000), tri(0, .5, 1), tri(0, 1, 2); bad = g.random((B, N)) < 1 / 730.5; fx = g.random((B, N)) < .03 / 365.25; fk = g.random((B, N)) < .01 / 365.25
r_f = S.trend_fund.values; r_f = r_f - np.log1p(r_f).mean(); r_x = S.trend_ex.values; r_x = r_x - np.log1p(r_x).mean(); cr = S.crash_b.values / S.crash_b.sum() * len(S) / 365.25; th = U["shut_10_25000"].values; th = th / th.sum(); ev = Y.ev_5000.values; he = Y.held_5000.values
cash = [0, 250, 500, 1000, 1500, 2000, 2500, 3750, 5000]; fo = np.array([0] + [C[f"forecast {c}"]["usd"] for c in cash[1:]]) / FULL; ra = np.array([0] + [C[f"random {c}"]["usd"] for c in cash[1:]]) / FULL; k = (.8 - ra[5]) / (fo[5] - ra[5]); share = k * fo + (1 - k) * ra
def run(A, w, pot, e, res=0., mix=False, thin=1., crowd=1., fail=True, crash=1., E_=None, badweek=True):
    """returns yearly %, worst fall % with stakes at zero, event dollars a year"""
    EE = E if E_ is None else np.full(B, float(E_)); q = np.full(B, float(A)); peak = q.copy(); worst = np.zeros(B); okx = np.ones(B, bool); okk = okx.copy(); got = np.zeros(B); left = np.zeros(B); part = {}; TH = np.array([.5 * U[f"shut_10_{a}"].sum() for a in (5000, 10000, 25000, 50000, 100000, 250000)])
    for t in range(N):
        n = NEW[:, t]
        if t == 0: part = {x: np.zeros(B) for x in "TXPERB"} | dict(s=np.zeros(B), cd=np.zeros(B), td=np.zeros(B))
        v = dict(P=pot * q * okx, E=np.minimum(e * q, 5000) * okk, T=w * q, R=res * q); x = np.where(okx, min(1, max(0, .25 - pot) / (.5 * w)) if w and mix else 0., 0.); v["X"] = v["T"] * x; v["T"] = v["T"] - v["X"]; v["B"] = q - sum(v[z] for z in "PETRX"); v["s"] = EE * np.interp(v["E"], np.array(cash) * crowd, share) / FULL; v["cd"] = crash * (kc + .27) / 100 * v["P"] * 10 * .79; v["td"] = thin * kt * np.interp(np.log(np.clip(q, 5000, 250000)), np.log([5000, 10000, 25000, 50000, 100000, 250000]), TH) * (v["P"] > 0) * np.minimum(1, q / 5000) * (1 if pot >= .1 else .52)
        for z in v: part[z] = np.where(n, v[z], part[z])
        i, j, m = I[:, t], J[:, t], K[:, t]; lm = np.log1p(mu / 100) / 365.25; s = part["s"]; pn = part["T"] * (r_f[i] + lm) + part["X"] * (r_x[i] + lm) + part["B"] * S.bills.values[i] + part["R"] * S.reserve.values[i] + part["cd"] * cr[i] + part["td"] * th[m] * (part["P"] > 0)
        L = np.minimum(500, .25 * part["E"]) * np.minimum(1, s / .17) * badweek; left = np.where(bad[:, t] & (s > 0), 5, left); z = np.where(s > 0, s * ev.mean() + np.sqrt(s) * (ev[j] - ev.mean()) + L / 730.5 - (left > 0) * L / 5, 0.); left = np.maximum(left - 1, 0); pn += z; got += z; held = np.where(s > 0, np.clip(s * he.mean() + np.sqrt(s) * (he[j] - he.mean()), 0, part["E"]), 0.)
        if fail:
            h = okx & fx[:, t]; pn -= h * (part["P"] + .5 * part["X"]); okx &= ~h
            for z in ("P", "cd", "td"): part[z] = np.where(h, 0, part[z])
            part["X"] = np.where(h, .5 * part["X"], part["X"]); h = okk & fk[:, t]; pn -= h * part["E"]; okk &= ~h
            for z in ("E", "s"): part[z] = np.where(h, 0, part[z])
        q = q + pn; peak = np.maximum(peak, q - held); worst = np.maximum(worst, 1 - (q - held) / peak)
    return 100 * ((q / A) ** (365.25 / N) - 1), 100 * worst, got / (N / 365.25)
def say(n, r): a, b, c = r; print(f"{n:66s} {np.median(a):5.1f} / {np.median(b):4.1f}  events ${np.median(c):5.0f}  20/5 {100 * ((a >= 20) & (b < 5)).mean():4.1f}%  30/5 {100 * ((a >= 30) & (b < 5)).mean():4.1f}%", flush=True)
if __name__ == "__main__":
    say("$10,000 trend 20 pot 10 events 20 (claimed 16.5 / 5.0)", run(1e4, .2, .1, .2)); say("  thin orders at 0", run(1e4, .2, .1, .2, thin=0)); say("  thin 0, no pot", run(1e4, .2, 0, .2)); say("  thin 0, ten times the bids", run(1e4, .2, .1, .2, thin=0, crowd=10)); say("  thin 0, 21 times the bids", run(1e4, .2, .1, .2, thin=0, crowd=20.9)); say("  thin 0, no invented bad week", run(1e4, .2, .1, .2, thin=0, badweek=False))
    say("$10,000 trend 30 pot 10 no events (claimed 6.9 / 3.9)", run(1e4, .3, .1, 0)); say("  thin orders at 0", run(1e4, .3, .1, 0, thin=0)); say("  no pot, broker only (claimed 6.1 / 4.2)", run(1e4, .3, 0, 0))
    say("  pot without failures", run(1e4, .3, .1, 0, fail=False)); say("  pot, thin 0, without failures", run(1e4, .3, .1, 0, thin=0, fail=False)); say("  no pot, without failures", run(1e4, .3, 0, 0, fail=False))
    for A, a, c in ((5e3, (.3, .1, 0), "6.9 / 3.9"), (25e3, (.4, .1, .2, 0., True), "12.9 / 5.0"), (5e4, (.4, .1, .1, .4, True), "10.7 / 4.8"), (1e5, (.4, .1, .05, .4, True), "9.3 / 5.0"), (2.5e5, (.3, .1, .02, .4), "7.4 / 3.8")): say(f"${A:.0f} their best mix (claimed {c})", run(A, *a)); say("  thin orders at 0", run(A, *a, thin=0))
    say("SMALL2 (claimed 14.7 / 4.4)", run(1e4, .2, .1, .1)); say("  thin 0", run(1e4, .2, .1, .1, thin=0)); say("  thin 0, ten times the bids (claimed with thin 8.2 / 3.7)", run(1e4, .2, .1, .1, thin=0, crowd=10))
    print("needed event dollars at $10,000 for 20/5: best chance over trend 0 to 40%, pot 0 or 10%, events 10 to 25%")
    for thin in (1, 0):
        for E_ in (2000, 3000, 3300, 3600, 4000, 5000, 5500, 6000):
            G = [((a >= 20) & (b < 5), (a >= 30) & (b < 5), c) for w in (.1, .2, .3) for p in (0, .1) for e in (.1, .2, .25) for a, b, c in [run(1e4, w, p, e, thin=thin, E_=E_)]]; x = max(G, key=lambda z: z[0].mean()); print(f"  thin {thin}, E ${E_}: 20/5 {100 * x[0].mean():.0f}% (then received ${np.median(x[2]):.0f}), 30/5 {100 * max(z[1].mean() for z in G):.0f}%", flush=True)
