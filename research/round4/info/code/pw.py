"""Counts and noise for the plan. Clues are SHUFFLED between days: no real link between a clue and an outcome is computed."""
from ev import *
K=[s for s in UNI['kraken'] if os.path.exists(D+f'kr/{s}.parquet')];new=[s for s in K if base(s) not in OLD]
e=events(sorted(set(K)));rs=np.random.default_rng(0)
print('events',len(e),'days',e.day.nunique(),'new coins',e.s.isin(new).sum(),e[e.s.isin(new)].day.nunique());print(e[['y','yraw','big','fall','sd','wait']].describe().round(3).to_string())
e=e[e.s.isin(new)]
for nm,yy in(('y',e.y),('big',e.big)):
    b=[cl(np.c_[rk(rs.normal(size=len(e))+rs.normal(size=99999)[e.day-e.day.min()]),basex(e)],yy.values,e.day.values)[0][0] for _ in range(200)];print(nm,'noise of a slope, half of clue shared by day',np.std(b).round(4),'least effect seen 4 times in 5 (one-sided 1%)',(np.std(b)*(2.33+.84)).round(3))
e.to_parquet(RUN+'ev_blind.parquet')
