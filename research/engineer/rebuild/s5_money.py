"""Every income and cost line per candidate and year, adding to the whole; places add up at every step."""
import sys; sys.path.insert(0, '/home/user/mint/research/engineer/rebuild')
from ledger import *
W = world(); rows = []; chk = []
def split(E, inc, dates, a='2020-01-01', b='2025-06-27'):
    """E and cumulative lines on daily marks. Points of compounded return, linked so that the lines add up exactly."""
    d = np.diff(inc, axis=0) / E[:-1, None]; r = E[1:] / E[:-1] - 1; k = np.where(np.abs(r) > 1e-12, np.log1p(r) / np.where(r == 0, 1, r), 1.); dl = d * k[:, None]; o = {}
    for y in list(range(2020, 2026)) + ['all']:
        m = (dates >= a) & (dates < b) & ((dates.year == y) if y != 'all' else True); s = dl[m]; L = s.sum(); yrs = m.sum() / 365.25 if y == 'all' else 1
        R_ = np.expm1(L / yrs); o[y] = 100 * s.sum(0) / yrs * (R_ / (L / yrs)); assert abs(o[y].sum() - 100 * R_) < 1e-9
    return o
for c in (1, 2, 3, 4, 5, 6):
    if c == 3:
        d, pl, inc, x = run_core(W); E = pl.sum(1); i = d.get_loc(pd.Timestamp('2015-10-01')); E_, I_, dt = E[i:], inc[i:], d[i:-1]; dt = d[i + 1:]    # a step ends at 16:00 of its day
        res = np.abs(E_ - 1 - I_.sum(1)) / E_
    else:
        S = simulate(W, c); i = S['i0']; res = np.abs(S['E'][i:] - 1 - S['inc'][i:].sum(1)) / S['E'][i:]; E_, I_ = S['E'][i::24], S['inc'][i::24]; dt = W['t'][i::24][:-1]
        j = W['t'].get_loc(pd.Timestamp('2020-01-01')); p = S['pl'][j:]; e = S['E'][j:]
        chk.append(dict(candidate=c, worst_residual=res.max(), **{f'{n} mean %': 100 * (p[:, k] / e).mean() for k, n in enumerate(PLACES[:6])}, bills_min=100 * (p[:, 0] / e).min(), dollars_min=100 * (p[:, 1] / e).min(), flags=int(S['flag'][j:].any(1).sum())))
    if c == 3: j = d.get_loc(pd.Timestamp('2020-01-01')); chk.append(dict(candidate=3, worst_residual=res.max(), **{f'{n} mean %': 100 * (pl[j:, k] / E[j:]).mean() for k, n in enumerate(PLACES)}, bills_min=100 * (pl[j:, 0] / E[j:]).min()))
    for y, v in split(E_, I_, dt).items(): rows.append(dict(candidate=c, year=y, **dict(zip(LINES, v)), whole=v.sum(), costs=-v[[6, 7, 8, 9, 10, 11, 12]].sum()))
T = pd.DataFrame(rows); T.round(4).to_csv(R + 'engineer/rebuild/out/lines_by_year.csv', index=False); C = pd.DataFrame(chk); C.to_csv(R + 'engineer/rebuild/out/places.csv', index=False)
pd.set_option('display.width', 250); print(T[T.year == 'all'].drop(columns='shock losses').round(2).T.to_string()); print(T[T.candidate == 5].round(2).T.to_string()); print(C.round(3).T.to_string())
# recorded series: dated, scaled, charged once?
d = pd.read_csv(R + 'grand3/portfolio/out/daily.csv', parse_dates=['date'], index_col=0); m = pd.read_csv(R + 'round4/fulltrend/out/crash_days.csv', parse_dates=['day'], index_col=0); s = d['crash orders cautious']
print('scale: crash_days.old/100 over series:', (m.old / 100 / s.reindex(m.index)).describe()[['min', '50%', 'max']].round(3).to_dict())
P = pd.Series(W['P'][24::24], W['days'][:len(W['P'][24::24])]); r = (P / P.shift(1) - 1); h = pd.Series(W['L'][1:], W['t'][:-1]); dip = (h.groupby(h.index.normalize()).min() / P.shift(1) - 1)
for k in (-2, -1, 0, 1, 2): print('day shift', k, 'link of crash income with the size of the day dip', round(s.corr(-dip.reindex(s.index + pd.Timedelta(days=k)).set_axis(s.index)), 3))
yrs = 2004 / 365.25; w = s['2020':'2025-06-26']; print('crash series a year %.3f; interest forgone on .10 at DTB3 %.3f' % (100 * w.sum() / yrs, 10 * d['T-bills']['2020':'2025-06-26'].sum() / yrs), '; reserve %.3f T-bills %.3f' % (100 * d['fund reserve cautious']['2020':'2025-06-26'].sum() / yrs, 100 * d['T-bills']['2020':'2025-06-26'].sum() / yrs))
