"""Income team, shared parts. Run from /tmp/work/income. Results go to res/<code>.json and res/<code>.parquet; entries.py turns them into entry files."""
import os, sys, json, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
sys.path.insert(0, "/home/user/mint/research/p226"); import bench as b
RAW, END, D = b.RAW, b.END, b.D; MY = f"{RAW}/income"; RES = "/tmp/work/income/res"; os.makedirs(RES, exist_ok=True); ann = 365 ** .5
def tbill(): a = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; a = pd.to_numeric(a, errors="coerce").ffill(); return (a / 36500).reindex(pd.date_range(a.index[0], END - D)).ffill()
TB = tbill(); M = b.mint()
def cal(x): return x.reindex(pd.date_range(x.index[0], min(x.index[-1], END - D))).fillna(0)
def sboot(x, L=91, B=4000, seed=1):
    """Yearly reward for risk with block error and one-sided p."""
    x = np.asarray(x, float); n = len(x); L = min(L, max(2, n // 8)); m, q = b._sums([x, x * x], L, B, seed); s = m / np.sqrt(np.maximum(q - m * m, 1e-18)); v = x.mean() / x.std(); return dict(sharpe=v * ann, se=float(s.std() * ann), p=float((s - s.mean() >= v).mean()))
def alone(x):
    x = x.dropna(); x = x[x.ne(0).cumsum() > 0]; j = x.index.intersection(M.index); m = M.best[j]; per = lambda s: s.groupby(s.index.to_period("M")).sum(); a, c = per(x[j]), per(m); w = c <= c.quantile(.2); k = .10 / (x.std() * ann); r = x["2018":]
    return dict(first=str(x.index[0])[:10], per_year_pct=36500 * x.mean(), risk_pct=100 * x.std() * ann, **sboot(x), since_2018=sboot(r) if len(r) > 400 else None, link_daily=float(x[j].corr(m)), link_monthly=float(a.corr(c)), pct_a_month_when_mint_worst_at_10pct_risk=100 * k * float(a[w].mean()), pct_a_month_otherwise=100 * k * float(a[~w].mean()), worst_fall_pct=100 * b.drawdown(x), by_year={int(y): round(100 * v.sum(), 2) for y, v in x.groupby(x.index.year)}, halves=[b.sharpe(x[:len(x) // 2]), b.sharpe(x[len(x) // 2:])])
def dump(code, o): json.dump(b.clean(o), open(f"{RES}/{code}.json", "w"), indent=1)
def show(code, o):
    r = o.get("real") or {}; a = o.get("alone") or {}; f = lambda v: None if v is None else round(v, 2); print(f"{code}: eq {f(r.get('eq_pp'))} ({f(r.get('se'))}) [{f(r.get('lo'))},{f(r.get('hi'))}] x2 {f(r.get('x2cost_pp'))} late {f(r.get('late_pp'))} noBest {f(r.get('without_best_year_pp'))} | alone S {f(a.get('sharpe'))} ({f(a.get('se'))}) p {f(a.get('p'))} pa {f(a.get('per_year_pct'))} 2018+ {f((a.get('since_2018') or {}).get('sharpe'))} link {f(a.get('link_daily'))}/{f(a.get('link_monthly'))} worst {f(a.get('pct_a_month_when_mint_worst_at_10pct_risk'))} cap {f(r.get('capital_share'))} win {r.get('window')}", flush=True)
def stream(code, s, x2=None, late=None, turnover=None, **more):
    """Income stream -> full record. s, x2, late: daily returns above T-bills."""
    s = cal(s); n, w = b.add_stream(s); n = n[:s.index[-1]]; g = lambda q: None if q is None else b.add_stream(cal(q))[0][:s.index[-1]]; r = b.evaluate(n, x2=g(x2), late=g(late), turnover=None if turnover is None else turnover * w, capital=w); o = dict(real=r, alone=alone(s), **more); s.to_frame("r").to_parquet(f"{RES}/s_{code}.parquet"); n.to_frame("r").to_parquet(f"{RES}/{code}.parquet"); dump(code, o); show(code, o); return o
def near(S): return {k: (lambda n, a: dict(eq_pp=b.gain(M.best[n.index], n)["gain"], sharpe=a["sharpe"]))(b.add_stream(cal(s))[0], sboot(cal(s))) for k, s in S.items()}
def swap(code, new, x2=None, late=None, **more):
    """MINT with a part exchanged: new is the complete account."""
    r = b.evaluate(new, x2=x2, late=late, turnover=more.pop("turnover", None), capital=more.pop("capital", None), twin=more.pop("twin", None), start=more.pop("start", None)); o = dict(real=r, **more); new.to_frame("r").to_parquet(f"{RES}/{code}.parquet"); dump(code, o); show(code, o); return o
def repair(c):
    """Bad ticks take the previous price; daily log moves limited to 30% (as TECH-1)."""
    c = c.copy()
    for _ in range(2): r = np.log(c).diff(); v = r.ewm(halflife=40, min_periods=30).std().shift(1); k = (r.abs() > 6 * v) & (r.abs() > .03) & ((r + r.shift(-1)).abs() < .3 * r.abs()); c[k] = c.shift(1)[k]
    r = np.log(c).diff().clip(-.3, .3).fillna(0); return np.exp(r.cumsum()) * c.iloc[0]
_Y = None
def yahoo(kinds=("other", "gold", "gold_like", "bench"), roles=("p", "e", "t", "b")):
    """{market: frame o, c (both adjusted), v}"""
    global _Y
    if _Y is None: _Y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "o", "c", "v", "adj", "m", "kind", "role"]); _Y = _Y[_Y.date < END]
    O = {}; y = _Y[_Y.kind.isin(kinds) & _Y.role.isin(roles)]
    for m, g in y.groupby("m"): g = g[(g.c > 0) & (g.adj > 0)].drop_duplicates("date").set_index("date").sort_index(); g.index = g.index.astype("datetime64[ns]"); k = g.adj / g.c; o = (g.o * k).where((g.o > 0) & ((g.o / g.c - 1).abs() < .25), g.adj); O[m] = pd.DataFrame(dict(o=o, c=g.adj, v=g.v, role=g.role))
    return O
def tstat(x, by):
    """Mean of events with whole periods as units."""
    x = pd.Series(np.asarray(x, float)); by = pd.Series(np.asarray(by)); k = x.notna(); x, by = x[k], by[k]; m = x.groupby(by).agg(["sum", "size"]); v = x.mean(); e = float(np.sqrt(((m["sum"] - v * m["size"]) ** 2).sum()) / len(x)) if len(x) else np.nan; return dict(mean=float(v), se=e, p=float(st.norm.sf(v / e)) if e else None, n=len(x), periods=len(m))
