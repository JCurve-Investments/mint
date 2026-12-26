from com import *
M = real(); n = len(M.p6) - 1; S0, Z0 = btc_sig(M), np.nan_to_num(np.minimum(.4 / (btc_vol(M) * 365 ** .5), 1)); G0, Y0 = np.nan_to_num(gold_sig(M)), np.nan_to_num(np.minimum(.12 / (gold_vol(M) * 252 ** .5), 1)); base = mint(M); wb0, wg0 = base["wb"].copy(), base["wg"].copy(); books0 = M.books.copy(); live = M.days >= START; l6 = np.repeat(live, 4)
def perbook(f, x):
    o = np.zeros(n)
    for h in range(4): o[h::4] = f(x[h::4], h)
    return o
def frozen(sig, size):
    o = size.copy()
    for a, b in spells(sig > 0): o[a:b] = size[a]
    return o
def timeexit(sig, L):
    o = np.zeros(len(sig))
    for a, b in spells(sig > 0): o[a:a + L] = 1       # leaves after L steps whatever the signal does; a new trade needs a new switch from 0 to 1 after that
    out = np.zeros(len(sig)); i = 0; s = np.r_[0, sig]
    while i < len(sig):
        if s[i + 1] > 0 and s[i] == 0: out[i:i + L] = 1; i += L
        else: i += 1
    return out
def norenter(sig, k):
    o = sig.copy(); last = -10 ** 9; on = False
    for i in range(len(sig)):
        if on:
            if sig[i] == 0: on = False; last = i
        elif sig[i] > 0 and i - last > k and (i == 0 or True): on = True
        o[i] = on
    return o
def weekly(x, k, off): i = np.arange(len(x)); j = np.maximum((i - off) // k * k + off, 0); return x[j]
B = lambda **k: dict(wb=btc_hold(M, **k), wg=wg0); G = lambda **k: dict(wb=wb0, wg=gold_hold(M, **k))
wS = [np.mean([b - a for a, b in spells(S0[h::4] > 0)]) for h in range(4)]; LB = int(round(np.mean(wS))); LG = int(round(np.mean([b - a for a, b in spells(G0 > 0)])))
mB = float(Z0[l6][S0[l6] > 0].mean()); mG = float(Y0[live][G0[live] > 0].mean()); dec = M.dec
P = {
 "btc enter+leave: always hold": B(sig=np.ones(n)), "btc enter+leave: always hold, no brake": B(sig=np.ones(n), brake=(9., 1.)), "btc enter+leave: constant holding, same average": dict(wb=np.full(n, wb0[l6].mean()), wg=wg0),
 f"btc leave: after a fixed {LB} days": B(sig=perbook(lambda s, h: timeexit(s, LB), S0)), "btc re-enter: not within 10 days": B(sig=perbook(lambda s, h: norenter(s, 10), S0)),
 "btc size: constant": B(size=np.full(n, mB)), "btc hold: size frozen at entry": B(size=perbook(lambda z, h: frozen(S0[h::4], z), Z0)), "btc band 0": B(band=0.), "btc cap 1": B(cap=1.), "btc brake off": B(brake=(9., 1.)),
 "gold enter+leave: always hold": G(sig=np.ones(M.n)), "gold enter+leave: constant holding, same average": dict(wb=wb0, wg=np.full(M.n, wg0[live].mean())), f"gold leave: after a fixed {LG} days": G(sig=timeexit(G0, LG)), "gold re-enter: not within 10 days": G(sig=norenter(G0, 10)),
 "gold size: constant": G(size=np.full(M.n, mG)), "gold hold: size frozen at entry": G(size=frozen(G0, Y0)), "gold band 0": G(band=0.), "gold cap 1": G(cap=1.), "gold brake off": G(brake=(9., 1.)), "both brakes off": dict(wb=btc_hold(M, brake=(9., 1.)), wg=gold_hold(M, brake=(9., 1.)))}
for h in range(4): P[f"btc one hour only: {6*h:02d}"] = dict(wb=books0[h], wg=wg0)
for q in range(7): P[f"btc weekly clock {q}"] = B(sig=perbook(lambda s, h: weekly(s, 7, q), S0), size=perbook(lambda s, h: weekly(s, 7, q), Z0))
A = {k: account(M, v) for k, v in P.items()}; m = account(M, base); c = rf(M)
# halves reset every 30 days instead of daily
q = account(M, base, parts=True); ra, rg = (q.btc + q.btc_cost + q.funding) / .5, (q.gold + q.gold_cost + q.gold_cash) / .5
def halves(k):
    a = b = .5; o = []
    for i, (x, y) in enumerate(zip(ra, rg)):
        t = a + b; a, b = a * (1 + x), b * (1 + y); o.append((a + b) / t - 1)
        if (i + 1) % k == 0: a = b = (a + b) / 2
    return pd.Series(o, q.index)
A["split reset every 30 days"] = halves(30) + q.resets.values; A["split never reset"] = halves(10 ** 9)      # full reset cost kept in the 30-day line, so its cost saving is not counted
O = {}
for w, (a, b) in W.items():
    T = {k: pair(m[a:b], v[a:b], c[a:b]) for k, v in A.items()}
    for g in ("btc one hour only", "btc weekly clock"):
        kk = [k for k in A if k.startswith(g)]; av = {f: [np.mean([T[k][f][0] for k in kk]), np.mean([T[k][f][1] for k in kk])] for f in ("raw", "equal_risk")}; av["range_equal_risk"] = [min(T[k]["equal_risk"][0] for k in kk), max(T[k]["equal_risk"][0] for k in kk)]; av["fall_plain"] = np.mean([T[k]["fall_plain"] for k in kk]); av["sharpe_plain"] = np.mean([T[k]["sharpe_plain"] for k in kk]); T[g + ": average"] = av
        for k in kk: T.pop(k)
    O[w] = T
    print("==", w)
    for k, v in T.items(): print(f"{k:52s} raw {v['raw'][0]:6.2f} ({v['raw'][1]:.2f})  equal risk {v['equal_risk'][0]:6.2f} ({v['equal_risk'][1]:.2f}) Sh {v['sharpe_plain']:.2f} fall {v['fall_plain']:.1f}")
# signal slid in time
rng = np.random.default_rng(3); R = {w: {"btc": [], "gold": []} for w in W}
for i in range(500):
    s = 4 * int(rng.integers(90, M.n - 90)); x = dict(wb=btc_hold(M, sig=np.roll(S0, s)), wg=wg0); y = dict(wb=wb0, wg=gold_hold(M, sig=np.roll(G0, s // 4)))
    for nm, z in (("btc", x), ("gold", y)):
        r = account(M, z)
        for w, (a, b) in W.items(): v = pair(m[a:b], r[a:b], c[a:b], B=2); R[w][nm].append((v["raw"][0], v["equal_risk"][0]))
for w in W:
    for nm in R[w]: z = np.array(R[w][nm]); O[w][f"{nm} signal slid to 500 random places"] = dict(raw=[z[:, 0].mean(), z[:, 0].std()], equal_risk=[z[:, 1].mean(), z[:, 1].std()], share_of_copies_as_good=float((z[:, 1] <= 0).mean())); print(w, nm, O[w][f"{nm} signal slid to 500 random places"])
O["settings"] = dict(btc_spell_days=wS, fixed_exit_days=[LB, LG], const_size=[mB, mG]); save("ablation", O)
