"""Release days, how many stories move Bitcoin, limits of the news part, next-day volatility."""
import sys,json;sys.path.insert(0,'/home/user/w/r/research/grand/news');from t1 import *
T0,l=btc();px=Px(T0,l);S=stories();B=ban(px,S.m.values);out={};rng=np.random.default_rng(3)
cp={12.5:'2020-07-14 2020-08-12 2020-09-11 2021-04-13 2021-05-12 2021-06-10 2021-07-13 2021-08-11 2021-09-14 2022-04-12 2022-05-11 2022-06-10 2022-07-13 2022-08-10 2022-09-13 2022-10-13 2023-03-14 2023-04-12 2023-05-10 2023-06-13 2023-07-12 2023-08-10 2023-09-13 2023-10-12 2024-03-12 2024-04-10 2024-05-15 2024-06-12 2024-07-11 2024-08-14 2024-09-11 2024-10-10',13.5:'2021-11-10 2021-12-10 2022-01-12 2022-02-10 2022-11-10 2022-12-13 2023-01-12 2023-02-14 2023-11-14 2023-12-12 2024-01-11 2024-02-13 2024-11-13 2024-12-11 2025-01-15'}
rel=sorted(int((pd.Timestamp(d)+pd.Timedelta(hours=a)).timestamp()//60) for a,v in cp.items() for d in v.split())
k=px.ok(np.array(rel));C=px.controls(k,B);w=(k+T0)//10080
ci=h[h.title.str.contains(r'(?i)\bcpi\b|inflation')];cm=ci.m.values;kw=h[h.title.str.contains(r'(?i)\bcpi\b|inflation')&h.title.str.contains(r'(?i)drop|falls?\b|cool|hot|rise|rises|rose|higher|lower|below|above|comes? in|%|expected|slow|eas')].m.values
R=px.l[k+60]-px.l[k];g=[1,2,5,15,30,60];first=np.array([ (cm[(cm>=m)&(cm<m+720)][:1].tolist() or [np.nan])[0]-m for m in np.array(rel)]);f2=np.array([(kw[(kw>=m)&(kw<m+720)][:1].tolist() or [np.nan])[0]-m for m in np.array(rel)])
d=dict(n=len(k),explained={x:float(((px.l[k+x]-px.l[k])*R).sum()/(R**2).sum()) for x in g},abs60=float(np.abs(R).mean()*100),abs60_random=float(np.abs(px.l[C+60]-px.l[C]).mean()*100),abs2=float(np.abs(px.l[k+2]-px.l[k]).mean()*100),abs2_random=float(np.abs(px.l[C+2]-px.l[C]).mean()*100),first_any=float(np.nanmedian(first)),first_result=float(np.nanmedian(f2)),first_result_since2023=float(np.nanmedian(f2[np.array(rel)>27873000])))
late=np.where(np.isnan(f2),720,f2).astype(int);ok=late<60;d['share_result_within_60m']=float(ok.mean());q=k[ok];x=px.l[q+late[ok]]-px.l[q];r=R[ok];d['done_at_first_result']=float((x*r).sum()/(r**2).sum())
for a,b in((0,5),(0,60),(5,60),(10,60),(15,1440)):
    v=px.var(k,a,b)-px.var(C,a,b).mean(1);d[f'extra_pct_{a}_{b}']=float(80*np.sign(v.mean())*abs(v.mean())**.5)
out['cpi']=d;print({a:(b if not isinstance(b,float) else round(b,3)) for a,b in d.items()})
# how many stories move Bitcoin more than their own 20 random times
def rank(k,C,a,b):
    x=np.abs(px.l[k+b]-px.l[k+a]);y=np.abs(px.l[C+b]-px.l[C+a]);t=(x[:,None]>y).all(1).astype(float);w=(k+T0)//10080;e,s=clus(np.full(len(k),1/len(k)),t,w);return dict(share=e*100,se=s*100,chance=100/21)
k=np.unique(px.ok(S.m.values));C=px.controls(k,B);out['movers']={f'{a}_{b}':rank(k,C,a,b) for a,b in((-120,0),(-60,0),(0,5),(0,60),(10,60),(0,1440))};kc=px.ok(np.array(rel));out['movers']['cpi_0_60']=rank(kc,px.controls(kc,B),0,60);print({a:{x:round(float(y),2) for x,y in b.items()} for a,b in out['movers'].items()})
# range for the news part (root of extra variance x .8: an upper guide)
w=(k+T0)//10080;u=np.unique(w,return_inverse=True)[1];out['news_part']={}
for a,b in((0,60),(1,60),(5,60),(10,60),(30,60),(0,240),(10,240),(0,1440),(10,1440)):
    v=px.var(k,a,b)-px.var(C,a,b).mean(1);G=np.c_[np.bincount(u,v),np.bincount(u)];bs=[]
    for _ in range(3000):z=G[rng.integers(0,len(G),len(G))].sum(0);bs.append(z[0]/z[1])
    f=lambda m:float(80*np.sign(m)*abs(m)**.5)
    e,hi=f(v.mean()),f(np.percentile(bs,97.5));out['news_part'][f'{a}_{b}']=dict(est=e,lo=f(np.percentile(bs,2.5)),hi=hi,acc_needed_est=(.5+.1/e if e>0 else None),acc_needed_at_top=(.5+.1/hi if hi>0 else None))
print({a:{x:(None if y is None else round(y,3)) for x,y in b.items()} for a,b in out['news_part'].items()})
# next-day volatility
r5=l[5:]-l[:-5];i0=(-T0)%1440;dd=np.arange(i0,len(l)-1440,1440);rv=np.array([(np.diff(l[a:a+1441:5])**2).sum() for a in dd]);day=(dd+T0)//1440
jm=np.array([np.abs(np.diff(l[a:a+1441:15])).argmax() for a in dd]);js=np.array([(np.diff(l[a:a+1441:15])**2).max() for a in dd])/rv
cs=confirmed();cnt=np.array([((cs>=T0+a+(j+1)*15-120)&(cs<np.minimum(T0+a+(j+1)*15+120,T0+a+1440))).sum() for a,j in zip(dd,jm)])
D=pd.DataFrame(dict(day=day,lv=np.log(rv),js=js,news=(cnt>0)*1.));D['w']=np.log(pd.Series(rv).rolling(7).mean());D['m']=np.log(pd.Series(rv).rolling(30).mean());D['y']=D.lv.shift(-1);D['jn']=D.js*D.news;D['one']=1.
D=D[(D.day<20119)].dropna().reset_index(drop=True)
b0=['one','lv','w','m','js'];b1=b0+['news','jn'];st=int(np.searchsorted(D.day,19358));P={0:[],1:[]}   # scored 2023 on, when the feed is dense
for s in range(st,len(D),30):
    for n,b in((0,b0),(1,b1)):
        tr=D.iloc[:s-1];be,*_=np.linalg.lstsq(tr[b].values,tr.y.values,rcond=None);sg=(tr.y-tr[b]@be).var();P[n]+=list(D[b].iloc[s:s+30].values@be+sg/2)
y=D.y.iloc[st:].values;Q=[np.exp(y-np.array(P[n]))-(y-np.array(P[n]))-1 for n in(0,1)];df=Q[0]-Q[1];g=(D.day.iloc[st:]//7).values;e,s=clus(np.full(len(df),1/len(df)),df,g)
X=D[b1].values;be=np.linalg.lstsq(X,D.y.values,rcond=None)[0];u=D.y.values-X@be;XI=np.linalg.inv(X.T@X);V=XI@(X.T*(u**2))@X@XI
out['vol']=dict(loss_base=float(Q[0].mean()),gain_pct=float(e/Q[0].mean()*100),gain_se_pct=float(s/Q[0].mean()*100),p=float(pn(e/s)),days=len(df),news_days=float(D.news.iloc[st:].sum()),coef={c:[float(be[i]),float(V[i,i]**.5)] for i,c in enumerate(b1)});print(out['vol'])
json.dump(out,open('t3.json','w'),indent=1,default=float)
