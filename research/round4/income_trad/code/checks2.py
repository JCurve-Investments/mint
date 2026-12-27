import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from t5 import *
    from t1 import one,P as PP
from opt import *
o={}
# T1 by hand: hold to the end only, no daily model marks
rr=fred('DTB3')/100
def held(m,vs,cv):
    p=px(m); d=p.join((fred(vs)/100).rename('v'),how='inner').dropna(); S=d.c.values; r=rr.reindex(d.index,method='ffill').values; A=atm(d.v.values,.22); T=21/252
    K1=S*np.exp(-.5*A*np.sqrt(T)); K2=S*np.exp(-2*A*np.sqrt(T)); s1=smile(A,.22,S,K1,T); s2=smile(A,.22,S,K2,T); q=.02 if m=='^GSPC' else np.clip(np.log(p.adj/p.c).diff(252).reindex(d.index).shift(1).fillna(0).values,0,.08)
    pr=put(S,K1,r,q,s1,T)-put(S,K2,r,q,s2,T)-cv*(vega(S,K1,r,q,s1,T)+vega(S,K2,r,q,s2,T))-6e-5*S
    E=S[21:]; pay=np.maximum(K1[:-21]-E,0)-np.maximum(K2[:-21]-E,0); return float(np.mean((pr[:-21]-pay)/(K1-K2-pr)[:-21])*12*100)
o['T1 S&P yearly % of max loss, held-to-end vs book']=[held('^GSPC','VIXCLS',.004),json.load(open(OUT+'t1.json'))['SPX 1990-2025']['mean']]
o['T1 QQQ']=[held('QQQ','VXNCLS',.004),json.load(open(OUT+'t1.json'))['QQQ']['mean']]
o['T1 USO']=[held('USO','OVXCLS',.01),json.load(open(OUT+'t1.json'))['USO']['mean']]
# T5 planted: add 5 points a year at every fund's own 5% swing equivalent (Sharpe .7)
s=X.std()*np.sqrt(12)
for nm,Y in (('planted Sharpe +1.0 in a random third',X+ (np.random.default_rng(1).random(X.shape[1])<.34)*1.0*s/12),):
    for k,p in(('a',False),('b',True)): g=run(Y,p)[0]; q=rep(g); o[f'T5{k} {nm}']=[q['sr'],q['se']]
for w in (24,60):
    for k,p in(('a',False),('b',True)): q=rep(run(X,p,w=w)[0]); o[f'T5{k} window {w}']=[q['sr'],q['se'],q['mean']]
# each fund alone, share-free since its 37th month: distribution (not to pick from)
al={}
for c in X:
    z=pd.DataFrame({'x':X[c],'a':m,'b':m.shift(1)}).dropna().iloc[36:]
    if len(z)>36: al[c]=(betas(z.values)[0]*1200,resid_sr(z.values,12),len(z))
A=pd.DataFrame(al,index=['alpha','sr','n']).T; o['funds with share-free gain above zero']=[int((A.alpha>0).sum()),len(A)]; o['median, best three (hindsight)']=[float(A.alpha.median()),A.sort_values('sr').tail(3).round(2).to_dict('index')]; o['median fund swing %']=float((X.std()*np.sqrt(12)*100).median())
json.dump(o,open(OUT+'checks2.json','w'),indent=1,default=float)
for k,v in o.items(): print(k,v)
