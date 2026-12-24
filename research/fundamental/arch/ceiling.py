"""How many independent bets? Skill per market and links between trend streams, measured on the panel."""
from port import *
M = markets(); O = {}
for u, v in UNI.items():
    U = universe(M, *v); W = weights(U['z'], U['two'], 'equal'); i = np.arange(len(W)) // 5 * 5; X = np.nan_to_num(W[i] / np.maximum(U['sd'][i], 1e-5)); L = 1 + U['lag']; H = np.vstack([np.zeros((L, X.shape[1])), X[:-L]]); S = H * U['R'] - np.abs(np.diff(H, axis=0, prepend=0)) * U['cost']; live = np.isfinite(U['z']); d = pd.DataFrame(np.where(live, S, np.nan), U['ix']); wk = d.resample('W').sum(min_count=1); k = wk.columns[wk.notna().sum() > 150]; wk = wk[k]; sr = wk.mean() / wk.std() * 52 ** .5; C = wk.corr(min_periods=100).values; iu = np.triu_indices(len(k), 1); c = np.nanmean(C[iu]); n = len(k); s1 = sr.mean(); cl = U['cls'][k]
    Cf = np.nan_to_num(C, nan=c); np.fill_diagonal(Cf, 1); ev = np.linalg.eigvalsh(Cf).clip(0); neff_pc = ev.sum() ** 2 / (ev ** 2).sum()
    O[u] = dict(markets=n, mean_sharpe=round(s1, 3), se=round(sr.std() / (n / (1 + (n - 1) * max(c, 0))) ** .5, 3), by_class={x: [round(sr[cl == x].mean(), 3), int((cl == x).sum())] for x in np.unique(cl)}, mean_link=round(c, 3), effective_bets=round(n / (1 + (n - 1) * c), 1), effective_bets_eigen=round(neff_pc, 1), portfolio_if_equal=round(s1 * (n / (1 + (n - 1) * c)) ** .5, 3), ceiling_infinitely_many=round(s1 / c ** .5, 3) if c > 0 else None); print(u, O[u])
need = {}
for base in (1.7, 1.0):
    for add in (1, 5, 10):
        s = ((base + add / 14) ** 2 - base ** 2) ** .5; need[f'MINT at {base}, +{add}'] = dict(extra_sharpe=round(s, 2)) | {f'bets at Sharpe {x}': round((s / x) ** 2) for x in (.1, .2, .3, .5)}
O['needed'] = need; print(json.dumps(need, indent=0)); save('ceiling', O)
