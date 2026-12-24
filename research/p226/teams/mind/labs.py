"""Laboratory of every entry at its own format, horizon, market count and measured link. Results cached in /tmp/work/mind/lab. usage: labs.py size|stream|price"""
from run_c import *
g = lambda c, k="forecast": json.load(open(f"{RES}/{c}.json")).get(k) or {}
lk = lambda c: g(c).get("link")
SIZE = {"U-MIND": "btc", "S6-H8": "btc", "GOLD-MACRO": "gold", "GOLD-G7": "gold", "GOLD-LEARN": "gold", "TM-BTCFAC": "btc", "TM-GOLDFAC": "gold", "V2-LEARN": "btc", "U3-ML": "btc", "U3-LEARN": "btc", "HYB1-REGIME": "gold", "FULLMODEL-BTC": "btc", "FULLMODEL-GOLD": "gold", "VV-FULL": "btc", "MI1-E-LEARN": "btc", "TM-BANDIT": "btc", "ALL-TOGETHER": "btc"}
DIRE = {"DIR-H6": ("btc", dict(h=1, halflife=3)), "DIR-H8": ("gold", dict(h=1, halflife=3)), "DIR-H10": ("gold", dict(h=1, halflife=3)), "TRANSFER-BTC": ("btc", {}), "SHARES-BTC": ("btc", dict(halflife=20)), "HYB1-INTONLY": ("btc", {}), "C5-NEWS": ("btc", dict(h=1, halflife=2))}
STR = {"V2-SIGNALS": dict(markets=20), "TREES-MONTHLY": dict(markets=20, h=20, halflife=20), "TRANSFER-ADAPT": dict(markets=20), "S2-CLUES": dict(markets=20), "BREADTH1": dict(markets=20), "MI1-D5": dict(markets=20), "Q7-EXPERTS": dict(markets=20), "CLONES-FOUR": dict(markets=20, h=10), "MI1-CAUSE-RULE": dict(markets=20, active=.2), "C5-DIPS": dict(markets=20, active=.15), "DIP-HEDGE": dict(markets=8, active=.3), "DIR2-T2": dict(markets=4, h=1, halflife=2), "V2-D3": dict(markets=2, active=.15), "MI1-D6": dict(markets=3), "BRK-MONTH": dict(markets=2, active=.13), "TM-LEARN": dict(markets=2), "TM-RLS": dict(markets=2), "ENGINE": dict(markets=8)}
FROM = {"MI1-D6": None, "ENGINE": None, "TM-BANDIT": None, "VV-FULL": None, "MI1-E-LEARN": None, "ALL-TOGETHER": None, "V2-D3": None, "BRK-MONTH": None, "DIP-HEDGE": None, "S2-CLUES": None}
def get(c):
    l = None if c in FROM else lk(c)
    if c in SIZE: return lab("size", SIZE[c], l)
    if c in DIRE: a, k = DIRE[c]; return lab("direction", a, l, **k)
    if c in STR: return lab("stream", "btc", l, cost=.0004, n=60, **STR[c])
    if c == "MI1-A-GOLD": return lab("filter", "gold", l, h=20, halflife=20)
def px_(R): return np.cumprod(1 + np.clip(R, -.6, .6), 1)
def late1(H): return np.c_[np.zeros((len(H), 1)), H[:, :-1]]
def bandm(w, k): o = np.zeros_like(w); c = np.zeros(len(w)); return np.stack([(c := np.where((np.abs(w[:, t] - c) >= k) | ((w[:, t] == 0) & (c != 0)), w[:, t], c)) for t in range(w.shape[1])], 1)
def volsize(R, a): v = np.sqrt(pd.DataFrame(R.T ** 2).ewm(alpha=.034, min_periods=20).mean().bfill().values.T); return np.minimum(OWN[a][0] / np.maximum(v * OWN[a][1] ** .5, 1e-6), .85)
def f_v1(R): H = b.rule(R, R)[0]; return bandm(H, .2)
def f_experts(R): return late1(bandm(experts_hold(px_(R)) * volsize(R, "btc"), .1))
def f_dist(R): return late1(np.stack([np.nan_to_num(edist(p, "btc", .001, .4, 365, 0, start=280)) for p in px_(R)]))
def f_plan(a):
    X = dict(btc=.0209, gold=.00756)[a]
    def f(R): P = px_(R); s = volsize(R, a); yr = np.arange(P.shape[1]) // 365; return late1(bandm(np.stack([np.nan_to_num(plan(np.log(p), X, yr, 0, first=600, iters=200)) for p in P]) * s, .1))
    return f
PRICE = {"S2-V1": (f_v1, "btc", 100), "MI1-E-OTHERS": (f_experts, "btc", 60), "PLANNER-BTC": (f_plan("btc"), "btc", 30), "PLANNER-GOLD": (f_plan("gold"), "gold", 30), "MI1-E-DIST": (f_dist, "btc", 10)}
def price(c):
    f = f"/tmp/work/mind/lab/price_{c}.json"
    if not os.path.exists(f): fn, a, n = PRICE[c]; json.dump(b.clean(b.lab_price(fn, a, n=n)), open(f, "w"))
    return json.load(open(f))
if __name__ == "__main__":
    for c in {"size": list(SIZE) + list(DIRE) + ["MI1-A-GOLD"], "stream": STR, "price": PRICE}[sys.argv[1]]: r = (price if sys.argv[1] == "price" else get)(c)["results"]; print(c, {k: v["gain"] for k, v in r.items()}, flush=True)
