import sys,io,contextlib
src=open('t5c.py').read(); 
with contextlib.redirect_stdout(io.StringIO()): exec(src.split("print('## checks")[0])
b=rd('spent_value_age_band_btc'); bands=[x for x in b if x.startswith('spent_value')]; tot=rd('spent_value_btc').value; old1=b[[x for x in bands if any(k in x for k in('1y_2y','2y_3y','3y_5y','5y_7y','7y_10y','10y_plus'))]].sum(axis=1)
print('source check: bands against total, worst relative gap',float(((b[bands].sum(axis=1)/tot)-1)['2012':].abs().max()),' old bands (1 year=365.25?) against >=365d, median gap',float((old1/S-1)['2012':].abs().median()))
B=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); ret=p.pct_change(); 
def book(w,side=0):
    k=(w/2).clip(-1,1).rolling(5).mean(); 
    if side: k=k.where(k*side>0,0).where(k.notna())
    pos=(k*(.4/365**.5)/r.B.rolling(60).std()).clip(-1,1); g=pos.shift(1)*ret-5e-4*pos.diff().abs().shift(1)-1e-4*pos.shift(1).abs(); return g,pos.shift(1)
W1=raw(S).shift(1); rng=np.random.default_rng(1)
def bs(x,bl=60,nb=2000): n=len(x); v=x.values; return np.std([v[((rng.integers(0,n,n//bl+1)[:,None]+np.arange(bl)).ravel()[:n])%n].mean() for _ in range(nb)])
T={'2013-18':slice('2013','2018'),'2019-25':slice('2019',None)}
for n,z in T.items():
    for s,nm in((0,'both sides'),(1,'long side'),(-1,'short side')):
        g,pos=book(W1,s); x=g[z].dropna(); q=x-pos[z].mean()*ret[z]; print(n,nm,f'Sharpe {x.mean()/x.std()*365**.5:+.2f} ({bs(x)/x.std()*365**.5:.2f}); average position {pos[z].mean():+.2f}; beyond holding that average {q.mean()*36500:+.1f} ({bs(q.dropna())*36500:.1f}) points a year')
g,_=book(W1)
def beside(g,z):
    d=pd.DataFrame(dict(e=(B.e1-B.tb),g=g.copy())); d['g']=pd.Series(g.values,g.index).reindex(d.index); 
    d=d[z].dropna(); s=d.e.std(); m=.75*d.e/s+.25*d.g/d.g.std(); m=m/m.std()*s; return (m-d.e)*36500,np.corrcoef(d.e,d.g)[0,1]
# e1 labelled D is the move over day D; p labelled D closes day D, so ret[D] is the same day
for n,z in(('2015-18',slice('2015-10','2018')),('2019-25',slice('2019',None))):
    D,k=beside(g,z); R=[beside(book(pd.Series(np.roll(W1.values,j),W1.index))[0],z)[0].mean() for j in rng.choice(np.arange(200,len(W1)-200),200,replace=False)]; print(n,f'a quarter beside E1: {D.mean():+.2f} ({bs(D):.2f}) points a year on the Bitcoin half at equal swing; link with E1 {k:+.2f}; shifted clues mean {np.mean(R):+.2f} spread {np.std(R):.2f}')
