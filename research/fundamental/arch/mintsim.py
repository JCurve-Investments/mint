"""Best MINT rebuilt with switches. Logic from the profit audit's core.py; checked against t3/best.parquet."""
from lib import *
sys.path.insert(0, '/home/user/mint/research/p226'); import bench as b
LAM = .5 ** (1 / 20)
@njit(cache=True)
def sim(p, F, sd, lag, cap, tv, band, brake, cost, const, ppy, every, freeze):
    """p price at decisions, F desired signal known then. Returns the weight decided at i. The brake looks at the book's own value."""
    n = len(p); w = np.zeros(n); eq = pk = 1.; held = 0.; dw = np.zeros(n)
    for i in range(n):
        if i > lag: eq *= 1 + w[i - 1 - lag] * (p[i] / p[i - 1] - 1) - dw[i - 1 - lag] * cost; pk = max(pk, eq)
        t = 0.
        if F[i] == F[i] and F[i] > 0 and sd[i] == sd[i]:
            t = min(cap, (const if const > 0 else min(tv / (sd[i] * ppy ** .5), 1.)) * F[i])
            if brake and eq < .85 * pk: t *= .5
        if i % every == 0 and ((abs(t - held) > band and not (freeze and held > 0)) or (t == 0 and held > 0)): dw[i] = abs(t - held); held = t
        w[i] = held
    return w, dw
_px = pd.read_parquet(f'{RAW}/trend/btc1h.parquet').c; _px = _px[_px.index < END]
def _btc():
    import zipfile, csv, io, glob
    cb = json.load(open(f'{RAW}/cb.json')); s = {}
    for r in cb:
        if r[0] < 1502928000: s[r[0] + 3600] = float(r[4])
    for f in sorted(glob.glob(f'{RAW}/spot/BTCUSDT-1h-*.zip')):
        if f[-11:-4] > '2025-06': continue
        z = zipfile.ZipFile(f)
        for l in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if l[0].isdigit(): t = int(l[0]); t = t // 1000000 if t > 1e14 else t // 1000; s[t // 3600 * 3600 + 3600] = float(l[4])
    p = pd.Series(s).sort_index(); p.index = pd.to_datetime(p.index, unit='s'); return p.reindex(pd.date_range(p.index[0].ceil('h'), p.index[-1], freq='h')).ffill()
import os
_f = '/tmp/work/arch/btch.parquet'
if not os.path.exists(_f): _btc().to_frame('c').to_parquet(_f)
PX = pd.read_parquet(_f).c
def _sd(r): return np.sqrt((pd.Series(r) ** 2).ewm(alpha=1 - LAM, adjust=False, ignore_na=True).mean().values)
def btc_leg(sig=None, cap=.85, tv=.4, band=.2, brake=True, const=0., hours=(0, 6, 12, 18), every=1, cm=1., fund=.03, parts=False, late=0, freeze=False):
    """sig(price array, sd) -> F at each decision"""
    six = PX[PX.index.hour % 6 == 0]; R = []; W = []; T = []; X = []
    for h in hours:
        q = six[six.index.hour == h]; p = q.values; r = np.r_[np.nan, p[1:] / p[:-1] - 1]; sd = _sd(r); F = (np.r_[np.full(30, np.nan), (p[30:] > p[:-30]) * 1.] if sig is None else sig(p, sd)).astype(float)
        w, dw = sim(p, F, sd, 0, cap, tv, band, brake, .0008, const, 365., every, freeze); c = dw * (.0008 + .02 * sd) * cm; w, c = pd.Series(w, q.index), pd.Series(np.nan_to_num(c), q.index)
        ww = w.shift(late).reindex(six.index).ffill(); p0 = q.reindex(six.index).ffill(); g = ww.shift(1) * (six - six.shift(1)) / p0.shift(1); g = g.sub(c.shift(late).reindex(six.index).fillna(0), fill_value=0) if len(hours) else g
        lab = (six.index - pd.Timedelta('1s')).normalize(); R.append(g.groupby(lab).sum()); W.append(ww.shift(1).groupby(lab).mean()); T.append(pd.Series(dw, q.index).groupby(q.index.normalize()).sum()); X.append(w)
    w = pd.concat(sort=True, objs=W, axis=1).mean(axis=1); r = pd.concat(sort=True, objs=R, axis=1).mean(axis=1) - w * fund / 365
    return (r[r.index < END], w, pd.concat(sort=True, objs=T, axis=1).mean(axis=1)) if not parts else (r, X)
_g = pd.read_csv(f'{RAW}/b1/GCF.csv', index_col=0, parse_dates=True)['close']; GC = _g[(_g.index < END) & (_g > 0)]
RF = pd.to_numeric(pd.read_csv(f'{RAW}/t3/dtb3.csv', index_col=0).iloc[:, 0], errors='coerce'); RF.index = pd.to_datetime(RF.index); RF = (RF[RF.index < END].ffill() / 100)
def gold_leg(sig=None, cap=.85, tv=.12, band=.2, brake=True, const=0., every=1, cm=1., cash=True, late=0, pc=None, start=None, freeze=False):
    pc = GC if pc is None else pc; cal = pd.date_range(pc.index[0], END - pd.Timedelta('1D')); cc = pc.reindex(cal).ffill(); p = pc.values; sd = _sd(np.r_[np.nan, p[1:] / p[:-1] - 1])
    F = ((cc.rolling(50).mean() > cc.rolling(200).mean()) & cc.rolling(200).mean().notna()).reindex(pc.index).values.astype(float) if sig is None else sig(p, sd)
    F = np.where(pc.index < (start or '2015-07-20'), 0., F.astype(float)); w, dw = sim(p, F, sd, 1, cap, tv, band, brake, .0032, const, 252., every, freeze); c = np.nan_to_num(dw * (.0032 + .02 * sd)) * cm; L = 1 + late
    pos = pd.Series(w, pc.index).shift(L).fillna(0); g = pos.shift(1).fillna(0) * pc.pct_change().fillna(0) - pd.Series(c, pc.index).shift(L).fillna(0); P = pos.reindex(cal).ffill(); rf = RF.reindex(pd.date_range(RF.index[0], cal[-1])).ffill().reindex(cal) - .0025
    r = g.reindex(cal).fillna(0) + ((1 - P.shift(1).fillna(0)) * rf.shift(1).fillna(0) / 365 if cash else 0); return r.shift(1).fillna(0), P.shift(2).fillna(0), pd.Series(dw, pc.index)      # booked a day later, as in best.parquet
M0 = b.mint()
def account(bt, gd, wb=.5, carry=True): 
    ix = M0.index; return wb * bt.reindex(ix).fillna(0) + (1 - wb) * gd.reindex(ix).fillna(0) + (.5 * M0.carry if carry else 0)
def stat(x): x = x.dropna(); return dict(cagr=round(100 * ((1 + x).prod() ** (365 / len(x)) - 1), 2), sharpe=round(b.sharpe(x), 3), fall=round(-100 * b.drawdown(x), 2), vol=round(100 * x.std() * 365 ** .5, 2))
if __name__ == '__main__':
    bt, gd = btc_leg(), gold_leg(); a = account(bt[0], gd[0])
    for n, x, y in (('btc', bt[0], M0.btc), ('gold', gd[0], M0.gold), ('best', a, M0.best)):
        for s in ('2020-01-01', '2015-07-21'):
            u, v = x.reindex(M0.index)[s:'2025-06-26'], y[s:'2025-06-26']; print(n, s, stat(u), stat(v), 'corr', round(np.corrcoef(u, v)[0, 1], 4), 'corr shifted', round(np.corrcoef(u.shift(1).fillna(0), v)[0, 1], 4), round(np.corrcoef(u.shift(-1).fillna(0), v)[0, 1], 4))
