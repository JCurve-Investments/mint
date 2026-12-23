from run import *
import subprocess, io, time
from concurrent.futures import ThreadPoolExecutor
R_ = {}
g = yjs("GLD"); R_["F3 gold"] = stats(one(S, np.log(g).diff())); btc = yjs("BTC-USD"); R_["bitcoin, shown"] = stats(one(S, np.log(btc[btc.index.isin(S.index)]).diff()))
for f in ("IEF", "TLT"): c = np.log(yjs(f)).diff(); T = one(S, c); R_[f"{f} to 2012"] = stats(T[:"2012"]); R_[f"{f} 2013 on"] = stats(T["2013":]); R_[f"{f} all"] = stats(T)
# US with proper bond arithmetic
y = tn / 100; y1 = y.shift(1); dur = (1 - (1 + y1 / 2) ** -20) / y1; bb = (-dur * y.diff() + .5 * 80 * y.diff() ** 2 + (y1 - .0) / 252).clip(-.06, .06); R_["F1 formula bond with interest"] = stats(one(sp, bb)[:"2001-12-31"]); T = one(sp, b)[:"2001-12-31"]; R_["F1 without Oct 1987 to Jan 1988"] = stats(T[(T.index < "1987-10-01") | (T.index > "1988-01-31")]); R_["F1 without largest 1% weeks"] = stats(T[T.y.abs() < T.y.abs().quantile(.99)]); m = R_["shift"] = {}
X = np.c_[np.ones(len(T)), T.t1, T.t3]; rr = lambda v: v - X @ np.linalg.lstsq(X, v, rcond=None)[0]; a, yy = rr(T.x.values), rr(np.clip(T.y.values, -4, 4)); c0 = np.corrcoef(a, yy)[0, 1]; gg = np.random.default_rng(970001); sh_ = [np.corrcoef(np.roll(a, int(k)), yy)[0, 1] for k in gg.integers(30, len(a) - 30, 1000)]; R_["shift"] = dict(link=c0, p=float(np.mean(np.array(sh_) >= c0)), spread=float(np.std(sh_)))
for lag in range(1, 9): pass
R_["by weeks after"] = {f"week {k}": stats(one(sp, b, 21, 1 + 5 * (k - 1))[:"2001-12-31"])["link"] for k in (1, 2, 3, 4, 6, 8)}
C_ = "DE GB FR IT JP CA AU CH SE NO NL BE DK ES AT NZ KR US".split()
def al(s):
    f = f"/tmp/e8/raw/e1/{s}.csv"
    if not os.path.exists(f):
        for _ in range(4):
            o = subprocess.run(["curl", "-s", "-m", "90", f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={s}&cosd=1957-01-01&coed=2025-05-31"], capture_output=True, text=True).stdout
            if o.startswith("observation_date"): open(f, "w").write(o); break
            time.sleep(3)
    if not os.path.exists(f): return None
    x = pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0]; x = pd.to_numeric(x, errors="coerce").dropna(); return x[x.index < "2025-06-01"]
with ThreadPoolExecutor(4) as ex: Y_ = list(ex.map(al, [f"IRLTLT01{c}M156N" for c in C_])); P_ = list(ex.map(al, [f"SPASTT01{c}M661N" for c in C_]))
Q = {}
for c, yl, px in zip(C_, Y_, P_):
    if yl is None or px is None: print("missing", c); continue
    d = pd.DataFrame(dict(y=yl, s=np.log(px).diff())).dropna(); dy = d.y.diff(); vs, vy = d.s.rolling(36, min_periods=24).std(), dy.rolling(36, min_periods=24).std(); T2 = pd.DataFrame(dict(x=-(d.s / vs).clip(-3, 3), y=(-(dy.shift(-2)) / vy).clip(-4, 4), a=dy / vy, b=dy.shift(1) / vy)).replace([np.inf, -np.inf], np.nan).dropna(); X2 = np.c_[np.ones(len(T2)), T2.a, T2.b]; r2 = lambda v: v - X2 @ np.linalg.lstsq(X2, v, rcond=None)[0]; a2, y2 = r2(T2.x.values), r2(T2.y.values); Q[c] = pd.Series(a2 / a2.std() * y2 / y2.std(), T2.index)
q4 = pd.DataFrame({c: v for c, v in Q.items() if c != "US"}); R_["F4 countries"] = dict(**test(q4.mean(axis=1).dropna(), 12, 6), each={c: [round(float(v.mean()), 3), len(v)] for c, v in Q.items()}); R_["US the same coarse way"] = dict(all=test(Q["US"], 12, 6) if "US" in Q else None, to_2001=test(Q["US"][:"2001"], 12, 6) if "US" in Q else None); R_["F4 to 2001 / after"] = [float(q4[:"2001"].mean(axis=1).mean()), float(q4["2002":].mean(axis=1).mean())]
json.dump(R_, open(f"{H}/out/follow2.json", "w"), indent=1, default=float); print("=====")
for k, v in R_.items(): print(k, json.dumps(v, default=lambda x: round(float(x), 4))[:620])
