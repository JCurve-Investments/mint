"""Topic 2: five rules, one per cause of missed rises, on least-used coins (dead ones included) and new shares."""
from com import *; import glob
def markets():
    U=set(pd.read_csv('/home/user/mint/research/refine/decide/out/unused_markets.csv').name.astype(str)); C=pd.read_parquet('/tmp/e8/raw/income/coins.parquet',columns=['s','date','c']); C['date']=pd.to_datetime(C.date); C=cut(C.set_index('date')); bn={'ADA','AVAX','BCH','DOGE','DOT','ETH','LINK','LTC','SOL','XRP','BTC'}; O={}
    for k,g in C.groupby('s'):
        b=k.replace('USDT','')
        if len(g)>=500 and b not in bn and b not in U and k not in U: s=g.c.astype(float); s=s[s>0]; (O.__setitem__('c_'+b,(s,365,'coin')) if s.pct_change().std()>.01 else None)      # dollar tokens out
    for f in sorted(glob.glob(RP+'y/*.json')):
        s=ybar(f)
        if s is not None and len(s)>1500: s=s[s.pct_change().abs().fillna(0)<.6]; O['n_'+os.path.basename(f)[:-5]]=(s,252,'share')
    return O
@njit(cache=True)
def book2(px,want,band,cap,dd,cut_):
    """MINT's book with the lock-out repaired: a first purchase always trades"""
    n=len(px); w=np.zeros(n); eq=pk=1.; h=0.
    for i in range(n):
        if i: eq*=1+h*(px[i]/px[i-1]-1); pk=max(pk,eq)
        t=min(want[i]*(cut_ if eq<(1-dd)*pk else 1.),cap) if want[i]==want[i] else 0.
        if abs(t-h)>band or (t==0 and h>0) or (h==0 and t>0): h=t
        w[i]=h
    return w
@njit(cache=True)
def zig(p,x):
    n=len(p); o=np.zeros(n); lo=hi=p[0]; up=False
    for i in range(n):
        if up:
            hi=max(hi,p[i])
            if p[i]<=hi*(1-x[i]): up=False; lo=p[i]
        else:
            lo=min(lo,p[i])
            if p[i]>=lo*(1+x[i]): up=True; hi=p[i]
        o[i]=up
    return o
@njit(cache=True)
def back(p,s):
    """1 while, within 20 days after the signal went off, the price is above its highest close of the 20 days before; then held"""
    n=len(p); o=np.zeros(n); end=-1; top=0.; on=False
    for i in range(1,n):
        if s[i-1]>0 and s[i]==0: end=i+20; top=p[max(0,i-20):i].max(); on=False
        if s[i]>0: end=-1; on=False
        if i<=end and end>0:
            if p[i]>top: on=True
        else: on=False
        o[i]=on
    return o
def hold(p,ppy,kind,rule='base',par=None):
    p=np.asarray(p,float); coin=kind=='coin'; R=.4 if coin else .12; r=np.r_[np.nan,p[1:]/p[:-1]-1]; v=np.maximum(ewsd(r),1e-6); s=pd.Series(p); sg=((s>s.shift(30)) if coin else (s.rolling(35).mean()>s.rolling(140).mean())).values.astype(float); warm=30 if coin else 140
    band,cap,cu=.2,.85,.5
    if rule=='DV': v=np.maximum(ewsd(np.where(np.isnan(r),np.nan,np.minimum(r,0)))*2**.5,1e-4)
    if rule=='NB': band,cap=0.,1.
    if rule=='NB_band': band=0.
    if rule=='NB_cap': cap=1.
    if rule=='BR': cu=.75
    if rule=='BR_none': cu=1.
    if rule[:2]=='E1':
        x=dict(E10=.10 if coin else None,E10_other=None if coin else .10,E10_half=.05 if coin else .5)[rule]; xs=np.full(len(p),x) if (x is not None and x<.5) else np.clip(np.nan_to_num(ewsd(r,60),nan=.05)*30**.5*(.5 if x==.5 else 1),.02,.6); z=zig(p,xs); z[:warm]=0; sg=np.maximum(sg,z)
    if rule=='RE': sg=np.maximum(sg,back(p,sg))
    size=np.nan_to_num(np.minimum(R/(v*ppy**.5),1)); return book2(p,sg*size,band,cap,.15,cu)
def ret(p,w,kind,cost=1.):
    lag=0 if kind=='coin' else 1; w=np.r_[np.zeros(lag+1),w][:len(p)]; r=np.r_[0.,p[1:]/p[:-1]-1]; return w*r-np.abs(np.diff(w,append=w[-1]))*(.0015 if kind=='coin' else .0005)*cost
RL=['E10','RE','DV','NB','BR']; NB=['E10_other','E10_half','NB_band','NB_cap','BR_none']
def run(P,rules,cost=1.,B=500,perm=None):
    D={r:{} for r in rules}; g=np.random.default_rng(perm or 0); info={}
    for k,(s,ppy,kind) in P.items():
        p=s.values.astype(float)
        if perm is not None: q=g.permutation(p[1:]/p[:-1]); p=p[0]*np.r_[1.,np.cumprod(q)]
        st=30 if kind=='coin' else 140; a=ret(p,hold(p,ppy,kind),kind,cost)[st:]; sa=a.std()
        if sa==0: continue
        for r in rules:
            b=ret(p,hold(p,ppy,kind,r),kind,cost)[st:]; sb=b.std(); D[r][k]=pd.Series((b/sb-a/sa)*ppy**.5 if sb>0 else 0*a,s.index[st:])
    O={}
    for r in rules:
        O[r]={}
        for g_ in('coin','share'):
            F=pd.DataFrame({k:d for k,d in D[r].items() if P[k][2]==g_}); V=np.nan_to_num(F.values); N=F.notna().values.astype(float); m=F.mean(); ix=boot(len(F),B,91); z=[]
            for i in ix: c=N[i].sum(0); ok=c>150; z.append((V[i].sum(0)[ok]/c[ok]).mean())
            O[r][g_]=dict(gain=float(m.mean()),se=float(np.std(z)),markets=F.shape[1],better=float((m>0).mean()))
        a,b=O[r]['coin'],O[r]['share']; d=(a['gain']+b['gain'])/2; e=.5*np.hypot(a['se'],b['se']); from math import erf; O[r]['pooled']=dict(gain=d,se=e,p=.5*(1-erf(d/e/2**.5)) if e>0 else 1.)
    return O
def show2(t,O): print(t); print(pd.DataFrame({r:{'coins':f"{v['coin']['gain']:+.3f} ({v['coin']['se']:.3f})",'shares':f"{v['share']['gain']:+.3f} ({v['share']['se']:.3f})",'pooled':f"{v['pooled']['gain']:+.3f} ({v['pooled']['se']:.3f})",'p':round(v['pooled']['p'],3),'better coins/shares':f"{v['coin']['better']:.2f}/{v['share']['better']:.2f}"} for r,v in O.items()}).T.to_string())
if __name__=="__main__":
    P=markets(); print(len(P),pd.Series([v[2] for v in P.values()]).value_counts().to_dict(),'coins that ended',sum(v[2]=='coin' and v[0].index[-1]<pd.Timestamp('2025-06-25') for v in P.values())); O={}
    # later prices must not move earlier holdings
    k=next(iter(P)); s,ppy,kind=P[k]; p=s.values.copy(); h=len(p)//2; p2=p.copy(); p2[h:]*=np.linspace(1,3,len(p)-h); print('future check',max(float(np.abs(hold(p,ppy,kind,r)[:h]-hold(p2,ppy,kind,r)[:h]).max()) for r in ['base']+RL+NB))
    O['main']=run(P,RL+NB); show2('main',O['main']); p_=sorted((O['main'][r]['pooled']['p'],r) for r in RL); O['holm']={}; mx=0
    for i,(x,r) in enumerate(p_): mx=max(mx,min(1,x*(5-i))); O['holm'][r]=mx
    print('Holm',O['holm']); O['double_cost']=run(P,RL,cost=2.,B=100); show2('double cost',O['double_cost']); sh=[run(P,RL+NB,perm=q,B=20) for q in(1,2,3)]; O['shuffled']={r:dict(coin=float(np.mean([x[r]['coin']['gain'] for x in sh])),share=float(np.mean([x[r]['share']['gain'] for x in sh]))) for r in RL+NB}; print('shuffled',clean(O['shuffled']))
    save('p2b',O)
