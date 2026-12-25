"""Does the trend income fade? Bitcoin half of MINT, and the same rule on other coins, slope of the yearly Sharpe on time, 91-day blocks. Description; the start year of a record is where it looks best."""
from q1_exits import *
M=D.real(); p=D.account(M,D.mint(M),parts=True); rf=D.rf(M); b=2*(p.btc+p.btc_cost+p.funding)-rf; O={}
def slope(x):
    t=np.arange(len(x))/365.25; t=t-t.mean(); z=x/x.std(); f=lambda T,Z:(T*Z).sum(-1)/(T*T).sum(-1)*365**.5; e=z-z.mean()-t*(t*z).sum()/(t*t).sum(); J=blocks(len(z)); return [float(f(t,z)),float(f(t[None],e[J]).std()),float(z.mean()*365**.5+f(t,z)*t[-1])]
for a in('2015-10-01','2016-10-01','2018-01-01','2020-01-01'): O[f'Bitcoin half since {a[:7]}: slope a year, error, level mid 2025']=slope(b[a:].values)
MK=markets(); Q={}
for S in('old','unused','fresh'):
    for k,(s,g,_) in MK[S].items():
        if g=='coin' and len(s)>500: o=rule(s.values.astype(float),True,0,0,True,True,.0015,.03/365)[0][210:]; Q[S+k]=pd.Series(o/max(o.std(),1e-9),s.index[210:])
C=pd.DataFrame(Q); m=C.mean(axis=1)[C.notna().sum(axis=1)>=20]; O['coins']=C.shape[1]; O[f'average of coins since {m.index[0].date()}: slope, error, level']=slope(m.values); O['coins, Sharpe of the average by year']={int(y):float(v.mean()/v.std()*365**.5) for y,v in m.groupby(m.index.year)}; O['one coin, average Sharpe by year']={int(y):float(v.mean().mean()*365**.5) for y,v in C.groupby(C.index.year)}
print(json.dumps(clean(O),indent=1)); save('q9b_fade',O)
