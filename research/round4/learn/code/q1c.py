"""Q1, cycle 2: differences between markets last about a year, so remember one year and give the money to the best third. q1c.py seen | fresh"""
from q1 import *
import glob
def fresh():
    O = {}; seen = set(pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["m"]).m.unique())
    for f in sorted(glob.glob(f"{RAW}/r4_partials/y/*.json")):
        n = os.path.basename(f)[:-5]
        try: z = json.load(open(f))["chart"]["result"][0]; q = z["indicators"]; s = pd.Series((q.get("adjclose") or [{}])[0].get("adjclose") or q["quote"][0]["close"], (pd.to_datetime(np.array(z["timestamp"]) + z["meta"].get("gmtoffset", 0), unit="s")).normalize(), dtype=float)
        except Exception: continue
        if n in seen: continue
        s = s[~s.index.duplicated()].dropna(); s = s[(s > 0) & (s.index < END)]["1995":]; r = s.pct_change(); r = r.where(r.abs() < .4, 0.)
        if len(r) > 1500 and (r == 0).mean() < .3: O[n] = r
    R = pd.DataFrame(O); return R[R.index.dayofweek < 5]
def top(X, act, step, mem, share=1 / 3):
    """X net per unit risk; weight 1 for the best share of markets by average daily income over the last `mem` days, else 0; monthly"""
    T, N = X.shape; Y = pd.DataFrame(np.where(act, X, np.nan)).rolling(mem, min_periods=mem // 2).mean().values; W = np.ones((T, N))
    for m in range(T // step):
        t = (m + 1) * step - 1; y = Y[t]; ok = np.isfinite(y) & act[t]
        if ok.sum() >= 9: W[t + 1:] = np.where(ok & (y >= np.quantile(y[ok], 1 - share)), 1., 0.)[None]
    return W
def one(R, ppy, step, c, mem=1., sh_=1 / 3):
    H, act = trend_books(R, ppy, ppy == 365); act = act.values; r = np.nan_to_num(R.values); h = H.values; X = h * r - c * np.abs(np.diff(h, axis=0, prepend=h[:1] * 0)); S = slice(step * 12, None); n = np.ones_like(X); b = book(n, H, R, act, c)[S]; W = top(X, act, step, int(mem * ppy), sh_); x = book(W, H, R, act, c)[S]; g = np.random.default_rng(1); z = []
    for _ in range(10): z.append(book(W[:, g.permutation(X.shape[1])], H, R, act, c)[S])
    P = top(np.nan_to_num(R.values) / np.maximum(vol(R).shift(1).fillna(1).values, 1e-4), act, step, int(mem * ppy), sh_); p = book(P, H, R, act, c)[S]            # plain price momentum chooses instead
    B, _ = beliefs(X, act, ppy, step, .35, 1.); return {"best third less equal": eq(x, b, ppy), "double cost": eq(book(W, H, R, act, 2 * c)[S], book(n, H, R, act, 2 * c)[S], ppy), "less wrong markets": eq(x, np.mean(z, 0), ppy), "price momentum chooses, less equal": eq(p, b, ppy), "less price momentum": eq(x, p, ppy), "pulled weights, memory 1 year": eq(book(B, H, R, act, c)[S], b, ppy), "Sharpe equal, best third": [sh(b, ppy), sh(x, ppy)], "markets": R.shape[1]}
if __name__ == "__main__":
    O = {}
    if mode == "seen":
        for h in "AB":
            for n, (R, V, p, s, c) in load(h).items():
                for m in (.5, 1., 2.): O[f"{n} {h} memory {m}"] = o = one(R, p, s, c, m); print(n, h, m, fmt(o["best third less equal"]), "| wrong", fmt(o["less wrong markets"]), "| price", fmt(o["price momentum chooses, less equal"]), "| pulled", fmt(o["pulled weights, memory 1 year"]), clean(o["Sharpe equal, best third"]))
    else:
        R = fresh(); print(R.shape, R.index[0]); O["fresh shares"] = o = one(R, 252, 21, .0005); [print(k, fmt(v) if isinstance(v, dict) else clean(v)) for k, v in o.items()]
        for m, q in ((.5, 1 / 3), (2., 1 / 3), (1., .5), (1., .2)): O[f"memory {m}, share {q:.2f}"] = one(R, 252, 21, .0005, m, q); print(m, q, fmt(O[f"memory {m}, share {q:.2f}"]["best third less equal"]))
    save("q1c_" + mode, O)
