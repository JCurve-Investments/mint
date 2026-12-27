import b3; from b3 import *
rel=[]
for k_ in K:
    if k_=='btc' or k_ not in qv: rel.append(0. if k_=='btc' else np.nan); continue
    s=qv[k_].dropna(); i=s.index[:90]; rel.append(np.log10(s[i].median()/max(qv.btc.reindex(i).median(),1)) if len(s)>90 and qv.btc.reindex(i).notna().sum()>30 else np.nan)
rel=np.array(rel); g=np.isfinite(rel); print('coins with entry size',g.sum()-1,'relative log size at entry pct',np.nanpercentile(rel[1:],[5,50,95]).round(2)); b3.IDIO=True; u=np.flatnonzero(g)
for a,s in(('2010',0.),('2015-10-01',.1)): fit(Z2,sel=u,a=a,shift=s,name=f'no slope {a}'); fit(Z2,sel=u,a=a,shift=s,cov=np.nan_to_num(rel),name=f'ENTRY-size slope {a}')
top=np.full(Z.shape,False)
for j,k_ in enumerate(K):
    if k_ in rk: top[j]=(rk[k_]<=20).values
top[0]=True; L=np.load(RV+'legs.npz'); dd=DAYS[(DAYS>=T(LG))&(DAYS<=T(Z_ if False else '2025-06-26'))]; b=pd.Series(L['b'],dd); gg=pd.Series(L['g'],dd); print('BTC-half vol by year',(b.groupby(b.index.year).std()*1911).round(1).to_dict(),'gold',(gg.groupby(gg.index.year).std()*1911).round(1).to_dict())
