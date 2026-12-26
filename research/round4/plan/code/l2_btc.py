"""Lock-out on Bitcoin itself: whole account, recorded costs, gold future. Description only."""
from l1_lock import *
P=btc6(); g=gold('future'); G,gv=gold_size(g); tb=bill().reindex(DAYS).values; F=funding(False); O=[]; t=tb/365; k=DAYS>=T('2015-10-01')
base={}
for ma in(False,True):
    for v,kw in VAR.items():
        H,W,B,S=books(P,ma,**kw); x=record(P,H,g,G,gv,F,tb).values; lk=(H==0)&(W>0)
        if v=='R0': base[ma]=x
        for nm,s in(('2015',k&(DAYS<=T('2025-06-30'))),('2020',(DAYS>=A)&(DAYS<=B_))):
            a,b,c=x[s],base[ma][s],t[s]; e=(b-c).std()/(a-c).std(); y=c+e*(a-c); d=y-b; s6=np.repeat(s,4); on=S[:,s6]>0; sp=[]
            for h in range(4):
                q=S[h,h::4][:len(s)][s[:len(S[h,h::4])]]; z=H[h,h::4][:len(s)][s[:len(S[h,h::4])]]; n=np.cumsum(np.diff(q,prepend=0)>0)*(q>0); j=n>0; gg=pd.Series(z)[j].groupby(n[j]); sp.append(((gg.max()==0)&(gg.size()>=5)).sum())
            O.append(dict(version='200-day' if ma else 'MINT',since=nm,rule=v,ret=growth(a),fall=fall(a),raw=36500*(a-b).mean(),raw_se=36500*block((a-b)/len(a)),equal_swing=36500*d.mean(),se=36500*block(d/len(d)),fall_equal_swing=fall(y),locked=100*lk[:,s6].sum()/on.sum(),locked_days_a_year=lk[:,s6].sum()/16/(s.sum()/365),missed_trends=sum(sp)/4,brake_no_cut=0.,days_changed=100*(np.abs(a-b)>1e-6).mean(),trades=(np.abs(np.diff(H[:,s6],axis=1))>0).sum()/4/(s.sum()/365)))
O=pd.DataFrame(O).round(2); print(O.drop(columns='brake_no_cut').to_string()); O.to_csv(OUT+'lock_btc.csv',index=False)
for ma in(False,True):
    H,W,B,S=books(P,ma); f=[]
    for h in range(4):
        w,z,b=W[h,h::4],H[h,h::4],B[h,h::4]; z0=np.r_[0,z[:-1]]; sw=(b>0)&(np.r_[0,b[:-1]]==0)&(z0>0)&(w>0); f+=list(zip(z0[sw],z[sw],w[sw])); 
    f=np.array(f); d=pd.date_range(D0,periods=len(W[0,0::4])); lk=[(d[i].date(),h) for h in range(4) for i in np.flatnonzero((H[h,h::4]==0)&(W[h,h::4]>0)) if d[i]>=T('2015-10-01')]; y=pd.Series([a.year for a,_ in lk]).value_counts().sort_index()/4; print('200-day' if ma else 'MINT','brake switched on while holding:',len(f),'times over four books; no cut followed:',int((f[:,1]==f[:,0]).sum()),'; lock days per book by year',y.to_dict())
