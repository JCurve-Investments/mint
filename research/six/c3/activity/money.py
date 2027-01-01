from act import *
def money(e,name,cost=2,step='exam'):
    e=e.dropna(subset=['A','V','r5']).reset_index(drop=True); E=np.full(len(e),np.nan)
    for i in range(30,len(e)): b=np.polyfit(e.V[:i],e.A[:i],1); E[i]=e.A[i]-np.polyval(b,e.V[i])
    e['E']=E; e=e[~np.isnan(E)]; Q=e.qV.fillna(0).values; c=(e.spr.values if cost=='real' else cost)*1e-4
    g=((e.r5-c)/e.sw).values; A={'all':np.ones(len(e)),'act':np.where(e.E>0,1.5,.5),'vol':np.where(Q>0,1.5,.5)}
    U,i=np.unique(e.D.dt.to_period('M').astype(str),return_inverse=True); M={a:np.bincount(i,w*g,len(U)) for a,w in A.items()}; T=len(U)/12
    def st(j,full=False):
        o={}; f={a:.1/np.sqrt(12)/M[a][j].std() for a in A}
        for a in A: o[a]=M[a][j].mean()*12*f[a]*100
        for a in('act','vol'):
            L=np.bincount(i,np.minimum(A[a]*g,0),len(U))[j].sum()*f[a]; L0=np.bincount(i,np.minimum(g,0),len(U))[j].sum()*f['all']; o['saved_'+a]=100*(1-L/L0)
        return o,f
    o,f=st(np.arange(len(U))); B=pd.DataFrame([st(rng.integers(0,len(U),len(U)))[0] for _ in range(2000)]); top=np.argsort(-g)[:10]
    for a in('act','vol'):
        led(step,f'MONEY {a} less all pts/yr',name,(o[a]-o['all'],(B[a]-B['all']).std(),len(e)),f'cost {cost}; all {o["all"]:.2f}'); led(step,f'loss saved % {a}',name,(o['saved_'+a],B['saved_'+a].std(),len(e)),f'best ten kept {100*(A[a]*g)[top].sum()*f[a]/g[top].sum()/f["all"]:.0f}%')
