"""Reviewer b: (a) causal sizing detail, luck limited to 30 picks; (b) what a useless / weak real clue does under rule 7 on real MINT; (c) forecast p-values corrected for many tests."""
import json,io,contextlib,numpy as np,pandas as pd
from scipy import stats as st
src=open('/home/user/mint/research/p226/review/b/r5_combine.py').read().split('# luck, two makers')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
cut={c:round(V[c]['real']['added_risk'],2) for c in C if 'added_risk' in V[c]['real']};print('size-cut entries, full-history risk share',cut)
print('in hindsight set:',{c:cut[c] for c in pos if c in cut});nc=[c for c in pos if c not in cut];print('hindsight without size-cut entries',len(nc),joint(nc,Z))
# trailing-year sizing, capped, idle warm-up left out
ZT=Z.copy()
for c in cut:
    s=pd.read_parquet(f'{RAW}/p226/{c}.parquet').r;w=V[c]['real']['window'];d=(s[w[0]:w[1]].dropna());d=(d-Mx.reindex(d.index));q=(d.rolling(730,min_periods=180).std()/Mx.reindex(d.index).rolling(730,min_periods=180).std()).shift(2);ZT[:,C.index(c)]=(d*(.2/q).clip(upper=1).fillna(0)).reindex(ix).fillna(0).values
print('hindsight, trailing two-year sizes',joint(pos,ZT));o,_=engine(b,ZT,S);show('engine, trailing two-year sizes',o)
Z0=Z.copy()
for j in range(len(C)):
    m=S[:,j]
    if Z[m,j].std()>1e-9: be=np.cov(Z[m,j],b[m]);Z0[m,j]-=Z[m,j].mean()-be[0,1]/be[1,1]*b[m].mean()
g=np.random.default_rng(5);W=[]
for it in range(150):
    q=np.concatenate([np.arange(a,a+91) for a in g.integers(0,len(b)-91,len(b)//91+1)])[:len(b)];bb=b[q];Q=np.where(S&S[q],Z0[q],0.);J=pick(bb,Q,S);W.append([ (lambda d:eqs(bb[t20],(bb+min(1,.3*bb[t20].std()/d[t20].std())*d)[t20]))(Q[:,g.choice(J,min(k,len(J)),replace=False)].sum(1)) for k in (30,47)])
W=np.array(W);print('luck with 30 / 47 picks: mean',W.mean(0).round(2),'sd',W.std(0).round(2),'q95',np.quantile(W,.95,0).round(2),'share>=9.14 / 8.92',(W[:,0]>=9.14).mean().round(3),(W[:,1]>=8.92).mean().round(3))
# (b)
import sys;sys.path.insert(0,'/home/user/mint/research/p226');import bench as B
M=B.mint();r=B.rets().reindex(M.index).fillna(0);res=[]
for a,k,lg in (('btc','mb',1),('gold','mg',3)):
  rr=r[a].values;sd=pd.Series(rr).ewm(halflife=20,min_periods=5).std().shift(1).bfill().values;u=pd.Series(rr/sd).clip(-4,4);f5=u.rolling(5).sum().shift(-5).fillna(0);f5=((f5-f5.mean())/f5.std()).values;L=B.LAG[a]
  for fmt in ('size','filter'):
    for rho in (0,.05,.1):
      G=[]
      for i in range(120):
        e=g.standard_normal(len(rr));x=np.zeros(len(rr));p=.5**.2
        for t_ in range(1,len(x)): x[t_]=p*x[t_-1]+(1-p*p)**.5*e[t_]
        z=pd.Series(rho*f5+(1-rho**2)**.5*x,M.index);m=pd.Series(B.policy(z.values,fmt),z.index).shift(lg);n,_=B.multiply(**{k:m});v=B.gain(M.best,n,B=600);l=st.spearmanr(z.values[:-6],f5[:-6])[0];G.append((v['gain'],v['se'],v['hi']<=0,v['hi']<=0 and l<=0))
      G=np.array(G,float);print(a,fmt,'link',rho,'mean gain %.2f sd %.2f mean se %.2f | money range wholly <=0: %.2f | rejected by final rule: %.2f'%(G[:,0].mean(),G[:,0].std(),G[:,1].mean(),G[:,2].mean(),G[:,3].mean()),flush=True)
# (c)
F=pd.Series({c:v['forecast_p'] for c,v in V.items() if v['forecast_p'] is not None}).sort_values();n=len(F);h=np.minimum(1,np.maximum.accumulate(F.values*(n-np.arange(n))));fd=np.minimum.accumulate((F.values*n/np.arange(1,n+1))[::-1])[::-1];T=pd.DataFrame(dict(p=F,holm=h,fdr=fd,zone=[V[c]['zone'][0] for c in F.index],gain=[V[c]['gain'] for c in F.index]));print(n,'forecast p, below .05:',(F<.05).sum());print(T.head(40).round(4).to_string())
