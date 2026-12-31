"""why is the rank link strong and the money weak?"""
import sys; A=sys.argv; sys.argv=['x','none']; exec(open('pairs.py').read().split("if __name__")[0])
def part(E,a,ctl,y):
    x=E[[a,y,'t']+ctl].dropna(); m=x.t.dt.to_period('M'); x=x[m.groupby(m).transform('size')>=5]; m=x.t.dt.to_period('M'); r=lambda c:(x[c].groupby(m).rank(pct=True)-.5).values; p,q=r(a),r(y)
    if ctl: C=np.c_[tuple(r(c) for c in ctl)]; p=p-C@np.linalg.lstsq(C,p,rcond=None)[0]; q=q-C@np.linalg.lstsq(C,q,rcond=None)[0]
    g=list(pd.Series(m.values).groupby(m.values).indices.values()); c=lambda i:np.corrcoef(p[i],q[i])[0,1]; B=[c(np.concatenate([g[k] for k in rng.integers(0,len(g),len(g))])) for _ in range(500)]; return f'{c(np.arange(len(p))):+.3f} ({np.std(B):.3f})'
beta=(lambda r:r.rolling(60,min_periods=40).cov(r.median(axis=1)))(np.log(d).diff())
for n,(s,a,b) in dict(up_seen=(1,'2021-12-12','2025-07-01'),up_F1=(1,'2020-06-01','2021-12-12'),down_F2=(-1,'2021-12-12','2025-07-01')).items():
    E=events(s,a,b); E['size']=[dv.at[t,x] for t,x in zip(E.t,E.s)]; q=d1.ffill(); E['simple']=[q[x].asof(t+20*D)/d1.at[t,x]-1 if t+20*D<=pd.Timestamp('2025-06-30') else np.nan for t,x in zip(E.t,E.s)]
    E['tdm']=[taker.at[t,x]-taker[x].loc[t-65*D:t-5*D].mean() for t,x in zip(E.t,E.s)]
    print('\n',n,'link of taker rank with swing',part(E,'r_taker',[],'v'),'with size',part(E,'r_taker',[],'size'))
    for c in('score','r_taker','r_fund','tdm'): print(f'  {c:8s} log/swing {part(E,c,[],"f")} | simple return {part(E,c,[],"simple")} | log, swing held equal {part(E,c,["v"],"f")} | simple, swing+size equal {part(E,c,["v","size"],"simple")}')
    x=E.dropna(subset=['simple','score']); hi=x.score>1; print('  mean simple 20-day return: long side %.2f%%, short side %.2f%%; medians %.1f, %.1f; worst single winners among shorts'%(100*x.simple[hi].mean(),100*x.simple[~hi].mean(),100*x.simple[hi].median(),100*x.simple[~hi].median()),(100*x.simple[~hi]).nlargest(4).round().tolist())
