from lib import *
X=load(); tb=X.tb; full=lambda a,b:a*(X.g_btc+X.idle_btc*tb)+b*(X.g_gold+X.idle_gold*tb)+(1-a-b)*tb
R=[]
for n,(a,b) in {'fused 100%':(.5,.5),'Bitcoin half':(1,0),'gold half':(0,1),'fused 70%':(.35,.35),'fused 40%':(.2,.2)}.items():
    r=full(a,b); y=(1+r).groupby(r.index.year).prod()-1; w=(1+r).cumprod(); w0=pd.concat([pd.Series([1.],[r.index[0]-pd.Timedelta('1D')]),w]); s=[d for d in pd.date_range('2015-10-01','2024-07-01',freq='MS')]
    q=np.array([w0[d+pd.DateOffset(years=1)-pd.Timedelta('1D')]/w0[d-pd.Timedelta('1D')]-1 for d in s]); mon=np.array([d.month for d in s])
    dd=1-w/w.cummax(); u=(dd<1e-12); gaps=np.diff(np.r_[-1,np.flatnonzero(u),len(u)-1]).max()
    R.append(dict(form=n,**{str(k):100*v for k,v in y.items()},win12=len(q),lost=100*(q<0).mean(),worst12=100*q.min(),bymonth=' '.join(f'{(q[mon==m]<0).sum()}/{(mon==m).sum()}' for m in range(1,13)),since2020=100*(q[[d.year>=2020 for d in s]]<0).mean(),fall=100*dd.max(),wait=gaps/30.4,ret=100*(w.iloc[-1]**(365/len(w))-1)))
D=pd.DataFrame(R).round(1); D.to_csv('out_real.csv',index=False); print(D.T.to_string())
