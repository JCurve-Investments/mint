"""Topic 1, cycle 2: does a trend book pay differently after its own falls? 185 bench markets. Then fall floors: neighbours, weekly checks, bigger jumps."""
from com import *; from p1 import sim,stats,KG,SN,compare,show_
P=panel(); A={}; kd={}
for k,(s,ppy,kind) in P.items():
    if k in('y_^VIX','y_^IRX'): continue
    sg,sz=panel_base(s.values,ppy,kind); r=panel_ret(s.values,sg*sz,kind); r[:200]=0; A[k]=pd.Series(r/np.std(r[200:])*.142/365**.5*(365/ppy)**.5,s.index); kd[k]='coin' if kind=='coin' else 'other'
O={}
@njit(cache=True)
def under(x):
    n=len(x); o=np.zeros(n); e=1.; pk=1.
    for i in range(n): o[i]=1-e/pk; e*=1+x[i]; pk=max(pk,e)
    return o
@njit(cache=True)
def ks(x,rule,p,q):
    """size in force each day (rules as in p1, no T-bills)"""
    n=len(x); o=np.zeros(n); W=pk=1.; k=1. if rule!=6 else min(1.,p*q); ref=False
    for i in range(n):
        o[i]=k; W0=W; W*=1+k*x[i]; kd=k*(1+x[i])/(1+k*x[i]); kn=kd
        if rule<=2:
            if W>pk: kn=max(0.,kd-p*(W-pk)/W); ref=False
            if rule==2 and W<=.9*pk and not ref: kn=1.; ref=True
        else: kn=max(0.,min(1.,p*(1-(1-q)*max(pk,W)/W)))
        k=kn; pk=max(pk,W)
    return o
def one(v,ppy):
    u=under(v); hi=u<=.05; lo=u>=.10; o=np.full(6,np.nan); sd=v.std()
    if lo.sum()>50 and hi.sum()>50: o[0]=(v[lo].mean()-v[hi].mean())/sd*ppy**.5
    for j,a in enumerate(((1,.5,0.),(2,.5,0.),(6,6.,.15),(6,6.,.10))): w=ks(v,*a); o[1+j]=((w-w.mean())*v).mean()*ppy*100
    w=brk(v); y=w*v; o[5]=(y.mean()/y.std()-v.mean()/sd)*ppy**.5; return o
@njit(cache=True)
def brk(x):
    """MINT's brake alone: half size while the book is 15% under its own high"""
    n=len(x); o=np.zeros(n); e=pk=1.; k=1.
    for i in range(n): o[i]=k; e*=1+k*x[i]; pk=max(pk,e); k=.5 if e<.85*pk else 1.
    return o
TN=['under 10%+ minus near high, Sharpe','S50 pts','R50 pts','T15x6 pts','T10x6 pts','brake, Sharpe']
def tests(A,kd,K=20,B=200,blk=1):
    """real minus shuffled copies, market by market; error: dates redrawn in 91-day blocks for all markets together"""
    g=np.random.default_rng(3); nm=list(A); pp={k:365 if kd[k]=='coin' else 252 for k in nm}; real_=np.array([one(A[k].values,pp[k]) for k in nm])
    def shuf(v):
        if blk==1: return g.permutation(v)
        m=len(v)//blk; return v[:m*blk].reshape(m,blk)[g.permutation(m)].ravel()
    sh=np.array([np.nanmean([one(shuf(A[k].values),pp[k]) for _ in range(K)],0) for k in nm]); c=np.array([kd[k]=='coin' for k in nm])
    F=pd.DataFrame(A); f=lambda X:np.array([np.nanmean(X[c],0),np.nanmean(X[~c],0)])
    # error of the real part: common blocks of dates are put in random order; the memory inside 91 days stays, so the spread shows luck between blocks
    ix=boot(len(F),B,91); Z=[]; V=F.values
    for i in ix[:B]:
        R=[]
        for j,k in enumerate(nm): v=V[i,j]; v=v[~np.isnan(v)]; R.append(one(v,pp[k]) if len(v)>300 else np.full(6,np.nan))
        Z.append(f(np.array(R)))
    se=np.nanstd(np.array(Z),0); r,s=f(real_),f(sh); O={}
    for t in range(6): O[TN[t]]={q:dict(real=r[j,t],shuffled=s[j,t],diff=r[j,t]-s[j,t],se=se[j,t]) for j,q in enumerate(('coin','other'))}; d=(r-s)[:,t].mean(); e=.5*np.hypot(se[0,t],se[1,t]); O[TN[t]]['pooled']=dict(diff=d,se=e,t=d/e)
    O['markets']=[int(c.sum()),int((~c).sum())]; return O
def extra():
    """least-used markets: coins outside the bench with 500+ days (dead ones included), not in decide's unused list; new Yahoo shares"""
    import glob; A={}; kd={}; U=set(pd.read_csv('/home/user/mint/research/refine/decide/out/unused_markets.csv').name.astype(str)); C=pd.read_parquet('/tmp/e8/raw/income/coins.parquet',columns=['s','date','c']); C['date']=pd.to_datetime(C.date); C=C[C.date<END]; bench_={'ADA','AVAX','BCH','DOGE','DOT','ETH','LINK','LTC','SOL','XRP','BTC'}
    S=[(f'c_{k}',g.set_index('date').c.astype(float),365,'coin') for k,g in C.groupby('s') if len(g)>=500 and k.replace('USDT','') not in bench_ and k not in U and k.replace('USDT','') not in U]+[(f'n_{os.path.basename(f)[:-5]}',ybar(f),252,'share') for f in sorted(glob.glob(RP+'y/*.json'))]
    for k,s,ppy,kind in S:
        if s is None or len(s)<500: continue
        if kind=='share': s=s[s.pct_change().abs().fillna(0)<.6]
        sg,sz=panel_base(s.values,ppy,kind); r=panel_ret(s.values,sg*sz,kind); r=r[(200 if kind=='share' else 30):]
        if r.std()>0: A[k]=pd.Series(r/r.std()*.142/ppy**.5,s.index[-len(r):]); kd[k]='coin' if kind=='coin' else 'other'
    return A,kd
if __name__=="__main__":
    for nm,(AA,KD) in dict(bench=(A,kd),least_used=extra()).items():
        for blk in(1,20): O[f'{nm}, copies of {blk}']=tests(AA,KD,blk=blk); print('==',nm,'copies made of blocks of',blk,O[f'{nm}, copies of {blk}']['markets']); [print('  ',k,clean(v)) for k,v in O[f'{nm}, copies of {blk}'].items()]
    M=real(); r=account(M,mint(M)); c=rf(M); ex=(r-c); kd['m']='coin'; u=under(ex.values); v=ex.values; O['MINT']={}
    for a,b in((0,.02),(.02,.05),(.05,.10),(.10,1)): z=(u>=a)&(u<b); O['MINT'][f'{a}-{b}']=dict(days=int(z.sum()),pts_a_year=float(36500*v[z].mean()),swing=float(100*v[z].std()*365**.5),se=float(36500*v[z].std()/z.sum()**.5))
    ac=[float(np.corrcoef(v[:-L],v[L:])[0,1]) for L in(1,2,5,10,20)]; w=pd.Series(v); vr={h:float(w.rolling(h).sum().var()/(h*w.var())) for h in(5,20,60,91)}; O['MINT']['autocorr']=ac; O['MINT']['variance_ratio']=vr; print(clean(O['MINT']))
    # planning paths again: frontier at a bad fall, neighbours, weekly, jumps
    n=len(v); CASH=.026/365; sw=v.std()*365**.5; g=np.random.default_rng(4); B,N=6000,3650; J=((g.integers(0,n,(B,N//91+1))[...,None]+np.arange(91))%n).reshape(B,-1)[:,:N]; lv=np.log1p(np.maximum(g.normal(14,4.6,B),-50)/100)/365+sw*sw/2/365-CASH
    w_=mint(M); q=pd.Series(np.nan_to_num(np.hypot(.5*w_['wb'][::4]*btc_vol(M)[::4],.5*np.r_[0,w_['wg'][:-1]]*gold_vol(M))),M.days)[START:].values; q=q/q.mean(); X=(v-v.mean()*q)[J]+lv[:,None]*q[J]; Xi=g.standard_normal((B//2,N))*sw/365**.5+lv[:B//2,None]; g2=np.random.default_rng(8); Xj=X[:B//2].copy(); Xj[g2.random(Xj.shape)<.01/365]-=.21
    RU={f'T{int(100*d)}x{m}':(6,float(m),d) for d in(.05,.075,.10,.15,.20,.25) for m in(3,4,5.5,8)}
    for nm,Y in(('planning',X),('independent',Xi),('halving_days',Xj)):
        R,Cn=compare(Y,CASH,RU); T=show_(R,10); T.to_csv(OUT+f'p1_floors_{nm}.csv',float_format='%.2f'); O['floors_'+nm]=T.to_dict('index'); print(nm); print(T[['ret','lo','hi','fall','bad','f10','size','timing','M_ret','M_se','B_ret','B_se','ever10']].round(1).to_string())
    save('p1b',O)
