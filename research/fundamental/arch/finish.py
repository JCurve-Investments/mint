"""Table of tests in the brief's format, and the daily returns of the changed accounts."""
from lib import *
R = json.load(open(f'{HERE}/results.json')); c, n, m = R['panel_confirmatory'], R['panel_neighbours'], R['mint']; X = pd.read_parquet(f'{A}/mint_designs.parquet'); X = X[X.index < END]
pts = lambda s, k: round(s * k * 14, 2)      # Sharpe difference to MINT points: C1, C2 per market, so x sqrt 2 for two unlinked halves; C3 is a portfolio figure
T = {}
for i, nm, mint, k in (('C1', 'proportional size', 'proportional size (C1 law)', 2 ** .5), ('C2', 'stay out of weak trends', 'stay out of weak trends (C2 rule)', 2 ** .5), ('C3', 'rank and concentrate', None, 1.)):
    v = c[i]; T[i] = dict(test=nm, kind='confirmatory', estimate_sharpe=v['est'], error=v['se'], range90=[v['lo'], v['hi']], p=v['p'], as_mint_points=[pts(v[q], k) for q in ('est', 'lo', 'hi')], doubled_costs=n[f'{i} costs x2']['est'], window='panel, 1928-2025 by class' if i != 'C3' else '1974-June 2025, coins 2018 on', on_mint=None if mint is None else {q: m[mint][q] for q in ('pp', 'se', 'lo', 'hi', 'x2', 'late', 'since2020')}, controls={k_: z[i]['found'] for k_, z in R['controls_panel'].items()}, verdict='No gain shown; on other markets a gain of .5 points is ruled out')
for k_, v in m.items():
    if isinstance(v, dict) and 'lo' in v: T[k_] = dict(kind='exploratory', estimate_points=v['pp'], error=v['se'], range90=[v['lo'], v['hi']], p=v['p'], doubled_costs=v.get('x2'), window='21 Jul 2015 to 30 Jun 2025', verdict='No gain shown' + ('; ruled out (upper end below +.5)' if v['hi'] < .5 else ''))
save('tests', T)
for k_, f in (('off: cap .85', 'cap_1'), ('proportional size (C1 law)', 'proportional'), ('stay out of weak trends (C2 rule)', 'abstain'), ('engine added at 20% of risk: index dips (near O4)', 'plus_dips'), ('engine added at 20% of risk: multi-market trend', 'plus_trend')): X[k_].to_frame('r').to_parquet(f'{A}/{f}.parquet')
f = lambda z: round((2.486 / z) ** 2); save('expected_return_data_need', {f'link {z}': f'{f(z)} independent bets for an 80% chance of seeing it at 5%; {round(f(z) / 16)} years at 16 bets a year' for z in (.02, .05, .1, .2)})
for i in ('C1', 'C2', 'C3'): print(i, T[i])
print(json.load(open(f'{HERE}/results.json'))['expected_return_data_need']); print({k: (v['by_market'], v['by_year']) for k, v in m.items() if k == 'off: cap .85'})
print(sum(v['verdict'].startswith('No gain shown;') for v in T.values()), len(T)); p = {k: 14 * ((b + 0) ** 0) for k, b in {}.items()}
for b0 in (1.7, 1.): print(b0, [round(14 * ((b0 ** 2 + s ** 2) ** .5 - b0), 2) for s in (.2, .34, .719, .763)])
