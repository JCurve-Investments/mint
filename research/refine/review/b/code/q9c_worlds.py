"""Q9: MINT + 200-day with and without the repair on other markets: coins with 200 days or more of extra history (the 200-day average on daily closes), and falls at equal risk."""
from q1_exits import *
MK=markets(); O={}
for S,KS in(('old',('old',)),('new',('unused','fresh'))):
    R={0:[],200:[]}; F={0:[],200:[]}; L={0:[],200:[]}
    for K in KS:
        for k,(s,g,_) in MK[K].items():
            if g!='coin' or len(s)<600: continue
            r=s.values.astype(float); px=np.r_[1.,np.cumprod(1+r)]
            for ma in(0,200):
                q=[]
                for fix in(False,True): w,lk,_,_,on=book(px,ma=ma,fix=fix); x=w[:-1]*(r-.03/365)-np.abs(np.diff(np.r_[0,w]))[:-1]*.0015; q.append(x[250:]); L[ma].append(lk[250:].sum()/max(on[250:].sum(),1)) if not fix else None
                if min(z.std() for z in q)<1e-9: continue
                R[ma].append((pd.Series(q[1]/q[1].std()-q[0]/q[0].std(),s.index[250:]),g)); F[ma].append([mdd(z/z.std()*.1/365**.5) for z in q])
    for ma in(0,200): O[f'{S} coins, {"MINT" if ma==0 else "MINT + 200-day"}']=dict(repair_gain=boot2(R[ma])['coin'],fall_before_after=(100*np.mean(F[ma],0)).tolist(),locked=float(np.mean(L[ma])),n=len(R[ma]))
print(json.dumps(clean(O),indent=1)); save('q9_coins',O)
