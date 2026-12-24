"""A: MINT's rule with and without each change. usage: panel.py coins|gold|shares|old|jump"""
from rl import *
import timing as T; from timing import run, TRAIL, HALFT, PROOF, BEHIND, rs, gold_on, drift, Q
import sz as SZ
def funcs(c, coin, jump=False):
    N = 365 if coin else 252; n1, n3 = (30, 91) if coin else (21, 63); up = lambda n: (c.values > c.shift(n).values); o1, o2 = up(n1), gold_on(c); two = lambda f: [(f(o), o, True) for o in (o1, o2)]
    if jump: J = T.jumpf(c, coin)["Q2-JUMP"]; return {"Q2-JUMP": [(a, o, True) for a, o in J]}
    F = {"TM-BTCOTH": [(np.mean([o1, up(n3), up(N), o2], 0), o1, True)], "SLOW-DRIFT": [(drift(c, o1), o1, True)], "Q6-HIGH": two(lambda o: Q.high52(c, coin))}
    for k, m, a in (("REV1-TRAIL", TRAIL, 5), ("SCALE1-TIME", HALFT, 10), ("SCALE1-PROOF", PROOF, 1), ("BEHIND-HALF", BEHIND, .5)): F[k] = two(lambda o: rs(m, a)(c, o))
    d = pd.DataFrame(dict(r=np.log(c).diff().fillna(0))); g = SZ.regime(d, 250).fillna(1.).values; F["MI1-E-REGIME"] = two(lambda o: o * g); u = d.r.std() * 252 ** .5 * .7; q = SZ.conf(d, u, 252).fillna(1.).values; F["MI1-E-CONF"] = [(o * q, o, False) for o in (o1, o2)]; return F
def go(name, P, coin, fee, jump=False):
    """Z[(idea, half, cost)][market] = block sums; half 0 = one-month rule (Bitcoin), 1 = 50/200 (gold)."""
    Z = {}
    for m, c in P.items():
        if len(c) < 450: continue
        xs = rf(c.index).values if not coin else 0.; start = c.index[min(200 if coin else 252, len(c) - 1)]; memo = {}
        def R(f, cm, force):
            k = (np.asarray(f, float).tobytes(), cm, force)
            if k not in memo: memo[k] = run(c, f, fee * cm, xs, force)[start:]
            return memo[k]
        try: FF = funcs(c, coin, jump)
        except Exception as e: print("skip", m, type(e).__name__); continue
        for code, L in FF.items():
            for h, (f, o, fo) in enumerate(L):
                for cm in (1, 2): Z.setdefault((code, h, cm), {})[m] = sums(R(f, cm, fo), R(o, cm, True))
    pickle.dump(Z, open(f"{WD}/A_{name}{'_jump' if jump else ''}.pkl", "wb")); print(name, len(P), {k[0]: len(v) for k, v in Z.items() if k[1:] == (0, 1)}, flush=True)
if __name__ == "__main__":
    w = sys.argv[1]; J = "jump" in sys.argv; cut = (lambda P, n: {m: P[m] for m in sorted(P)[:n]}) if J else (lambda P, n: P)
    if w == "coins": E_, btc, dr = early(); print(len(E_), "coins; dropped", dr, "median days", int(np.median([len(c) for c in E_.values()])), "first years", pd.Series([c.index[0].year for c in E_.values()]).value_counts().sort_index().to_dict(), "ended before mid-2025:", sum(c.index[-1] < pd.Timestamp("2025-06-01") for c in E_.values())); go("btc0", {"btc": btc}, True, .0015, J); go("early", cut(E_, 80), True, .002, J)
    if w == "gold": Y = yahoo_new(); go("goldlike", cut(Y["goldfund"] | Y["miner"], 60), False, .001, J); go("mineshare", {m: c["2017":] for m, c in Y["cryptoshare"].items()}, False, .001, J)
    if w == "shares": Y = yahoo_new(); P = panels(("shares", "ushares"), "reserve"); go("shares2", cut(Y["newshare"] | Y["newforeign"] | P["shares"] | P["ushares"], 60), False, .0005, J)
    if w == "old":
        P = panels(("coins",), "all"); go("oldcoins", cut(P["coins"], 60), True, .0015, J); Q_ = panels(("shares", "index", "raw", "money", "ushares"), "open"); go("oldshares", cut(Q_["shares"] | Q_["ushares"], 40), False, .0005, J); go("index", cut(Q_["index"], 40), False, .0005, J); go("raw", Q_["raw"], False, .0004, J); go("money", Q_["money"], False, .0004, J)
