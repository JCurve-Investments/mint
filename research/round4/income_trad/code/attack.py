# After seeing t234 (adversarial, not registered): is T4 smoothing, credit, or luck? and what is T2's -30% month?
from t234 import *
CC,T,P=load(); m=pd.read_csv(OUT+'spx_m.csv',index_col=0,parse_dates=True).iloc[:,0]; rf=fred('DTB3').resample('ME').mean().shift(1)/1200
c=[k for k in CC.columns if k.startswith(('All Macro','Equity indices M','Fixed income M','Currencies M','Commodities M'))]
S=pd.read_csv(OUT+'monthly_streams.csv',index_col=0,parse_dates=True); w=S.T2.nsmallest(5); print(w); print(CC.loc[w.index[0],c]*100)
raw=CC['All Macro Multi-style']; print('T2 unsized since 2013 less cost 2 at its swing:',sr(raw['2013':]-.2*raw['2013':].std()/np.sqrt(12),12),'without the worst month',sr(S.T2['2013':].drop(w.index[0])-2/1200,12))
import calendar
mon=lambda k:px(k).adj.resample('ME').last().pct_change()
hy=(mon('HYG')-mon('IEF')).dropna(); tb=(mon('IEF')-rf).dropna()
E=P.sub(rf.reindex(P.index),axis=0); res={}
def full(x,lab):
    Z=pd.DataFrame({'x':x,**{f'm{i}':m.shift(i) for i in range(4)},**{f'h{i}':hy.shift(i) for i in range(4)},'t':tb}).dropna()
    for a,b in((None,None),('2013',None)):
        z=Z[a:b]; r=resid_sr(z.values,12); al=betas(z.values)[0]*1200; res[f'{lab} {a or "2007"}-']=dict(alpha=al,resid_sr=r,se=blockse(lambda q:resid_sr(q,12),z.values,6),beta_sh=float(betas(z.values)[1:5].sum()),beta_cr=float(betas(z.values)[5:9].sum()),raw_excess=float(z.x.mean()*1200),swing=float(z.x.std()*np.sqrt(12)*100),desm_swing=float(z.x.std()*np.sqrt(12)*100*np.sqrt((1+z.x.autocorr())/(1-z.x.autocorr()))),worst=float(z.x.min()*100))
for k in ('iRVI','iQNT','iGBM','iMFT','iMST','iVOL','iHFC'): full(E[k],k)
b=(E[['iRVI','iQNT','iGBM','iMFT','iMST']]/E[['iRVI','iQNT','iGBM','iMFT','iMST']].std()).mean(axis=1); b=b/b.std()*E['iHFC'].std(); full(b,'five, equal risk')
full(b-2/1200,'five, less 2 points')
mu=CC['All Stock Selection Multi-style']; res['link iQNT with AQR share factors since 2013']=float(E.iQNT['2013':].corr(mu['2013':]))
for k,f in(('MERFX','MERGER-MERFX'),('SHRIX','CATASTROPHE-SHRIX')):
    s=cut(pd.read_csv(f'/mnt/project-files/track3/track3_{f}.csv',parse_dates=['date']).set_index('date').r); s=((1+s).resample('ME').prod()-1); s=s[s!=0]; res[k+' sum of years mean/sd %']=[float(s.mean()*1200),float(s.std()*np.sqrt(12)*100)]
json.dump(res,open(OUT+'attack.json','w'),indent=1)
for k,v in res.items(): print(k,{a:round(b,2) for a,b in v.items()} if isinstance(v,dict) else v)
