"""S3: averaging, or only other lengths? without coins; daily series (description after the test)"""
import sys; sys.argv=['x','/tmp/panel_res.pkl']
from show import est,R; from parts import *; import pan
for lab,f in(('without coins',('share','fund','futfx')),('without shares and coins',('fund','futfx'))): x=est('S3 five gold pairs',lambda d:d['n1'],fams=f); y=est('P2 size by swing',lambda d:d['a']-d['r'],fams=f); z=est('P1 gentler start',lambda d:d['a']-d['r'],fams=f); print(lab,'S3 %+.3f (%.3f)'%x[:2],'| P2 skill %+.3f (%.3f)'%y[:2],'| P1 skill %+.3f (%.3f)'%z[:2])
A=pickle.load(open('/tmp/panel_O.pkl','rb')); g=pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True).adj[:'2025-06-30'].dropna(); dt=np.r_[np.diff(g.index.values)/np.timedelta64(1,'D'),1.]; pp=g.values.astype(float); A['gold']=('gold',252.,g.index,pp,np.r_[pp[1:]/pp[:-1]-1,0.]-pan.TB.reindex(g.index,method='ffill').values/365*dt,.0005)
S={}; C={}
for m,(fam,ppy,idx,p,ex,c) in A.items():
    n=len(p); r=np.r_[np.nan,p[1:]/p[:-1]-1]; v=ew(r,.5**(1/20)); vy=np.fmax(v*ppy**.5,1e-4); tg=.7*pd.Series(vy).expanding(60).median().values; w0=np.where(tg==tg,np.minimum(tg/vy,1.),np.nan); no=np.full(n,np.nan); u=np.clip(ex,-8*np.nan_to_num(v,nan=.02),8*np.nan_to_num(v,nan=.02)); s0=int(ppy)+20
    H=[book(p,np.where(roll(p,a)>roll(p,b),1.,0.),w0,no,.15,0,0,0.,.2) for a,b in G5]; H.append(np.mean(H,0)); X=np.array([(h*u-c*np.abs(np.diff(h,prepend=0)))[s0:-1]/np.nan_to_num(tg[s0:-1],nan=9.) for h in H]); sd=X.std(1)
    if (sd==0).any(): continue
    S.setdefault(fam,[]).append((X.mean(1)/sd*ppy**.5*10,n)); d=pd.Series((X[5]/sd[5]-X[2]/sd[2])*10/ppy**.5,idx[s0:-1]); C.setdefault(fam,[]).append(d)
    if fam=='gold': pd.DataFrame(dict(one_pair=X[2]/sd[2],five_pairs=X[5]/sd[5])).set_index(idx[s0:-1]).mul(.1/252**.5).to_csv('daily_S3_gold.csv',float_format='%.6f')
for f,q in S.items(): w=np.array([n for _,n in q]); z=np.sum([x*n for x,n in q],0)/w.sum(); print(f'{f:6s} points at 10% swing: 35/140 42/170 50/200 60/240 70/280',z[:5].round(2),'mean of singles',z[:5].mean().round(2),'five together',z[5].round(2),'averaging itself %+.2f'%(z[5]-z[:5].mean()))
D=pd.DataFrame({f:pd.concat(q,axis=1).mean(axis=1) for f,q in C.items()}).sort_index(); D.to_csv('daily_S3_panel_gain.csv',float_format='%.5f'); print(D.groupby(D.index.year//5*5).sum().div(D.groupby(D.index.year//5*5).count()/252).round(2))
