"""Part 1b: eleven warnings against base rates. Outcome: worst fall from today's close within the next 20 days >= 4%."""
from base import *
M=real(); m=mint(M); P=account(M,m,parts=True,start=None); r=P.total; W=M.books; d=M.days; c=rf(M,None)
e=np.r_[1,np.cumprod(1+r.values)]; n=len(r); H=20           # e[i] = value at 00:00 of day i
fwd=np.array([1-(e[i+1:i+1+H]/np.maximum.accumulate(e[i:i+1+H])[1:]).min() if i+H<=n else np.nan for i in range(n)]); Y0=np.array([1-(e[i+1:i+1+H]/e[i]).min() if i+H<=n else np.nan for i in range(n)]); gain=np.array([100*(e[i+H]/e[i]-1) if i+H<=n else np.nan for i in range(n)])-H*100*c.values
p=pd.Series(M.p6[:-1:4],d); v=pd.Series(btc_vol(M)[::4],d); xq=lambda s,q,k:s.expanding(k).quantile(q)
f=pd.read_parquet(f"{RAW}/mind/funding.parquet"); f=f[f.s=='BTCUSDT']; t=pd.to_datetime(f.t,unit='s'); f=f[t<END]; fu=f.f.astype(float).groupby(t[t<END].dt.normalize().values).sum().reindex(d); fu7=(fu.rolling(7).mean()*365).shift(1)
w0=pd.Series(W.mean(0)[::4],d); w0=pd.Series(np.r_[[W[:,4*i].mean() for i in range(n)]],d)
young=np.zeros((4,n)); fs=np.zeros(4*M.n+1)
for h in range(4):
    k=0
    for i in range(n): k=k+1 if W[h][4*i]>0 else 0; young[h,i]=k
    on=W[h]>0; s=np.flatnonzero(on&~np.r_[False,on[:-1]]); q=np.flatnonzero(~on&np.r_[False,on[:-1]]); 
    for a,b in zip(s,q):
        if (W[h][a:b]*M.r6[a:b]).sum()<=0 and (b-a)/4<=10: fs[b]+=1
yg=np.where((young>0).any(0),np.where(young>0,young,1e9).min(0),0); fsd=pd.Series(fs[:-1].reshape(-1,4).sum(1),d).shift(1).fillna(0).rolling(60).sum()
wg=pd.Series(m['wg'],d).shift(1).fillna(0); vix=pd.read_csv(f"{RAW}/b1/VIX.csv",index_col=0,parse_dates=True); vix=vix[[x for x in vix.columns if x.lower() in('close','c')][0]]; vix=cutc(vix).reindex(d,method='ffill').shift(1)
E_=pd.Series(e[:-1],d); rd=p/p.shift(1)-1
S={'W1 price 40% above its 200-day average':p>1.4*p.rolling(200).mean(),'W2 funding above 20% a year':fu7>.2,'W3 swing above its past 80% point':v>xq(v,.8,365),'W4 swing below its past 20% point':v<xq(v,.2,365),'W5 Bitcoin size at its past 80% point':(w0>=xq(w0,.8,365))&(w0>0),'W6 fall of 2.5 swings yesterday':rd<-2.5*v.shift(1),'W7 all trends older than 30 days':pd.Series(yg>30,d),'W8 both halves at half size or more':(w0>=.5)&(wg>=.5),'W9 twelve false starts in 60 days':fsd>=12,'W10 MINT up 10% in 60 days':E_>1.1*E_.shift(60),'W11 VIX above 25':vix>25}
from numpy.random import default_rng
def test(on,y,g,a,B=5000,seed=3):
    k=(d>=a)&np.isfinite(y)&np.isfinite(g); o=on.values[k].astype(bool); y_=(y[k]>=.04).astype(float); g_=g[k]; N=len(o); f=lambda q:(y_[q].mean()-y_[~q].mean())
    lift=f(o); rg=default_rng(seed); sh=rg.integers(60,N-60,B); O=np.fft.rfft(y_); 
    cs=np.fft.irfft(O*np.conj(np.fft.rfft(o.astype(float))),N); no=o.sum(); z=cs[sh]/no-(y_.sum()-cs[sh])/(N-no); cg=np.fft.irfft(np.fft.rfft(g_)*np.conj(np.fft.rfft(o.astype(float))),N)[sh]/no
    return dict(days_on=int(no),share_on=o.mean(),chance_on=y_[o].mean(),chance_off=y_[~o].mean(),lift=lift,p=float((z>=lift-1e-12).mean()),next20_on=g_[o].mean(),next20_off=g_[~o].mean(),next20_on_se=float(cg.std()))
def holm(p):
    o=np.argsort(p); r_=np.empty(len(p)); q=0.
    for i,j in enumerate(o): q=max(q,min(1,(len(p)-i)*p[j])); r_[j]=q
    return r_
if __name__=='__main__':
    Ep=[(i,q,j,x) for i,q,j,x in episodes(r[START:],.04)]; idx=r[START:].index; pk=[idx[i] for i,*_ in Ep]; R=[]
    for k,s in S.items():
        a=T('2020-01-08') if 'funding' in k else T(START); q=test(s,Y0,gain,a); on_pk=[bool(s[x]) for x in pk if x>=a]; q|=dict(warning=k,falls_with_it=sum(on_pk),falls=len(on_pk),spells=int((s[a:]&~s[a:].shift(1,fill_value=False)).sum())); R.append(q)
    R=pd.DataFrame(R).set_index('warning'); R['holm']=holm(R.p.values); print((R*1).round(3).to_string())
    # planted: a warning that is on for 5 days before every fall in half of all falls plus noise; and random ones
    rg=default_rng(0); pl=pd.Series(False,d)
    for x in pk[::2]: pl[x-pd.Timedelta('5D'):x]=True
    pl|=pd.Series(rg.random(n)<.02,d); print('planted',test(pl,Y0,gain,T(START)))
    fa=[]
    for i in range(200): st=default_rng(i); z=np.zeros(n,bool); 
    for i in range(200):
        st=default_rng(100+i); z=np.zeros(n,bool); 
        for a in st.integers(0,n-30,40): z[a:a+st.integers(5,30)]=True
        fa.append(test(pd.Series(z,d),Y0,gain,T(START),B=500)['p'])
    print('empty: share under .05',np.mean(np.array(fa)<.05))
    # per fall: which warnings were on at the last high
    pf={str(x.date()):[k.split()[0] for k,s in S.items() if s[x]] for x in pk}; cnt=sum(s.astype(int) for k,s in S.items()); tt=[]
    k=(d>=T(START))&np.isfinite(Y0)
    for z in range(0,8): o=(cnt.values==z)&k; tt.append((z,int(o.sum()),float((Y0[o]>=.04).mean()) if o.sum() else None,float(gain[o].mean()) if o.sum() else None))
    print('number of warnings on',tt); print(pf)
    # best possible foresight: information needed
    y=(Y0>=.04); json.dump(clean(dict(table=R.reset_index().to_dict('records'),per_fall=pf,by_count=tt,base_rate=float(y[k].mean()),empty_false_alarm=float(np.mean(np.array(fa)<.05)))),open(OUT+'warnings.json','w'),indent=1)
