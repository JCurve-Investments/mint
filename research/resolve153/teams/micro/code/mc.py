"""RESOLVE-153 micro: shared parts. Run from /tmp/work/micro."""
import os, sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/mint/research/resolve153"); import res; b = res.b
import numpy as np, pandas as pd
from scipy import stats as st
RAW, END, D = b.RAW, b.END, b.D; N_ = f"{RAW}/r153_micro"; OUT = "/tmp/work/micro/out"; os.makedirs(OUT, exist_ok=True); M = b.mint(); LOW = .3541951600275804
BAD = r"^(?:USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI|USD1|XAUT|USTC|SUSD|USDE|DEFI|BTCDOM|BLUEBIRD|FOOTBALL)"; OLD9 = [x + "USDT" for x in "BTC ETH XRP BNB LTC ADA SOL DOGE LINK".split()]
def tbill(): a = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; a = pd.to_numeric(a, errors="coerce").ffill(); return (a / 36500).reindex(pd.date_range(a.index[0], END - D)).ffill()
TB = tbill()
def boot(x, L=91, B=4000, seed=1, ppy=365):
    """Mean of a daily series, % a year, with block error."""
    x = np.asarray(pd.Series(x).dropna(), float); s = 100 * ppy * b._sums([x], L, B, seed)[0]; v = 100 * ppy * x.mean(); e = float(s.std()); return dict(value=float(v), se=e, lo=v - 1.645 * e, hi=v + 1.645 * e, p=float(st.norm.sf(v / e)), n=len(x))
def tstat(x, by):
    x = pd.Series(np.asarray(x, float)); by = pd.Series(np.asarray(by)); k = x.notna(); x, by = x[k], by[k]; m = x.groupby(by).agg(["sum", "size"]); v = x.mean(); e = float(np.sqrt(((m["sum"] - v * m["size"]) ** 2).sum()) / len(x)); return dict(value=float(v), se=e, lo=v - 1.645 * e, hi=v + 1.645 * e, p=float(st.norm.sf(v / e)), n=len(x), periods=len(m))
def plink(P, block=91, B=3000, seed=1):
    """Pooled rank link over markets, blocks of days over all markets together. P: {market: (clue, result)}"""
    O = []; K = {}
    for m, (x, y) in P.items():
        a = pd.concat([x, y], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
        if len(a) < 60: continue
        q = a.rank(); q = (q - q.mean()) / q.std(); s = q.iloc[:, 0] * q.iloc[:, 1]; O.append(s); K[m] = float(s.mean())
    s = pd.concat(O); g = s.groupby((s.index - pd.Timestamp("1970-01-01")).days // block).agg(["sum", "count"]).values; r = np.random.default_rng(seed).integers(0, len(g), (B, len(g))); z = g[r].sum(1); e = float((z[:, 0] / z[:, 1]).std()); v = float(s.mean()); t = pd.Series(s.index).sort_values().iloc[len(s) // 2]; return dict(link=v, se=e, lo=v - 1.645 * e, hi=v + 1.645 * e, p=float(st.norm.sf(v / e)), n=len(s), markets=len(K), right_sign=sum(k > 0 for k in K.values()), halves=[float(s[s.index < t].mean()), float(s[s.index >= t].mean())])
def save(n, o): o = {k: v for k, v in o.items() if k != "account"}; json.dump(b.clean(o), open(f"{OUT}/{n}.json", "w"), indent=1); print("##", n, json.dumps(b.clean(o))[:3500], flush=True)
def acct(n, s): s.to_frame("r").to_parquet(f"{OUT}/s_{n}.parquet")
def J(g, n, n2, code, late=None):
    """Separate book beside MINT: full record, account saved."""
    r = res.judge(g, n, n2, late); acct(code, r.pop("account")); return r
def honest(P, h=1, block=91, seed=1, B=3000):
    """Link without using the whole sample's own average (which flatters persistent clues in short histories): clue against its past times return in past-volatility units, no centring. Also the same with every day's all-coin average return removed."""
    Z = pd.DataFrame({m: z for m, (z, y) in P.items()}); Y = pd.DataFrame({m: y.rolling(h).sum().shift(-h + 1) / (y.shift(1).rolling(60, min_periods=30).std() * h ** .5) for m, (z, y) in P.items()}).reindex(Z.index).clip(-6, 6); Y = Y.replace([np.inf, -np.inf], np.nan); O = {}
    for nm, (a, c) in dict(plain=(Z, Y), against_other_coins=(Z.sub(Z.mean(axis=1), axis=0), Y.sub(Y.mean(axis=1), axis=0))).items():
        if nm != 'plain' and Z.shape[1] < 3: continue
        k = a.notna() & c.notna(); s = (a * c).where(k); d = float(np.sqrt((a.where(k) ** 2).stack().mean() * (c.where(k) ** 2).stack().mean())); g = pd.DataFrame(dict(s=s.sum(axis=1), n=k.sum(axis=1))); g = g.groupby((g.index - pd.Timestamp("1970-01-01")).days // block).sum(); g = g[g.n > 0].values.astype(float); i = np.random.default_rng(seed).integers(0, len(g), (B, len(g))); q = g[i].sum(1); e = float((q[:, 0] / q[:, 1]).std()) / d; v = float(g[:, 0].sum() / g[:, 1].sum()) / d; O[nm] = dict(link=v, se=e, lo=v - 1.645 * e, hi=v + 1.645 * e, p=float(st.norm.sf(v / e)), n=int(k.values.sum()))
    return O
