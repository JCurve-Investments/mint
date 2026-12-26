"""Open histories and follow the money: python3 -B trace.py <world> <generator> [candidate] ; `crash` for the crash-book question. Parts are points of the account over the 3 years or over the worst fall."""
from lab import *
def legs(O,M,c):
    q=O[c]; s=slice(S0,DT); b=(M.p[24::24]/M.p[:-1:24]-1)[s]; g=M.g.reindex(pd.date_range(M.g.index[0],CAL[-1])).ffill().reindex(CAL).pct_change().fillna(0).values[s]; r=q.r[s]; k=dict(bitcoin=q.net[s]*b,gold=q.gold[s]*g)
    if c in('4','5','6','5b'): k['crash']=(q.R.K/q.R.E).values[:-1][s]*M.kd[s]
    if c=='3': k['crash']=.1*M.kd[s]
    if hasattr(q,'R'): k['costs']=-np.diff(q.R.cost.values)[s]/q.R.E.values[:-1][s]
    k['bills, funding, rest']=r-sum(k.values()); e=np.r_[1,np.cumprod(1+r)]; pk=np.maximum.accumulate(e); t=int(np.argmax(1-e/pk)); a=int(np.argmax(e[:t+1])) if t else 0
    return r,k,a,t,b
def show(w,gen,cs=('2','5','6','3'),n=300,top=3):
    Z=np.load(f'{TMP}{w}_{gen}.npz'); nm=list(Z['names']); a=np.mean([cagr(Z['R'][:,nm.index(c)]) for c in SIX],0); bad=np.argsort(a)[:top]; print(f'== {w} G{gen}: worst histories',bad,'mean return of the six',a[bad].round(1))
    for h in bad:
        O,M,x=one(w,gen,int(h),keep=True)
        for c in cs:
            r,k,i,t,b=legs(O,M,c); q=O[c]; on=q.net[S0:]>.0005; ent=int(((on[1:])&(~on[:-1])).sum()); v=np.sort(k['bitcoin'])[:5].sum(); print(f'h{h} {c:>2}: {cagr(r):6.1f}% a year | 3 years:',{y:round(100*z.sum(),1) for y,z in k.items()},f'| fall {fall(r):.1f} day {i}-{t}:',{y:round(100*z[i:t].sum(),1) for y,z in k.items()},f'| in Bitcoin {100*on.mean():.0f}% of days, {ent} entries, five worst days {100*v:.1f}, mean net {100*q.net[S0:].mean():.0f}')
def crash(n=300):
    rows=[]
    # real days
    calendar(RD); M=NS(**vars(REAL)); O=candidates(M,only=['5','L']); b=M.p[24::24]/M.p[:-1:24]-1; d=np.flatnonzero(M.kd!=0); rows.append(dict(where='real, 187 crash days',days=len(d),crash_book=1000*M.kd[d].mean()/100,trend=100*(O['5'].net[d]*b[d]).mean(),net=100*O['5'].net[d].mean(),worst_together=100*(O['5'].r[d]).min(),share_long=100*(O['5'].net[d]>.05).mean())); calendar(CAL)
    for w in('reversal','joint','failures'):
        for g in(1,2):
            X=[]
            for h in range(n):
                O,M,x=one(w,g,h,only=['5'],keep=True); b=M.p[24::24]/M.p[:-1:24]-1; k=(O['5'].R.K/O['5'].R.E).values[:-1]; d=np.flatnonzero((M.kd<-.02)&(np.arange(DT)>=S0)); X+=[(100*k[i]*M.kd[i],100*O['5'].net[i]*b[i],100*O['5'].net[i],100*b[i]) for i in d]
            X=np.array(X); rows.append(dict(where=f'{w} G{g}, book fills and Bitcoin falls on',days=len(X),bitcoin=X[:,3].mean(),crash_book=X[:,0].mean(),trend=X[:,1].mean(),net=X[:,2].mean(),share_long=100*(X[:,2]>5).mean(),worst_together=(X[:,0]+X[:,1]).min(),link=np.corrcoef(X[:,0],X[:,1])[0,1]))
    D=pd.DataFrame(rows); D.to_csv(HERE+'/out/crash_exposure.csv',index=False,float_format='%.3g'); print(D.round(2).to_string())
if __name__=='__main__':
    if sys.argv[1]=='crash': crash()
    else: show(sys.argv[1],int(sys.argv[2]))
