"""Q3 and Q9: lock-out in the live rule (function taken out of live.py) and in my own engine; the same for the 200-day version."""
from lib import *
import types, subprocess, math
src=subprocess.run(['git','-C','/home/user/mint','show','origin/claude/project-thread-1hg7pr:research/ideal/forward/v14/live.py'],capture_output=True,text=True).stdout
i=src.index('NEW, OLD ='); j=src.index('# ------------------------------------------------------------------ free prices'); L=types.ModuleType('live'); exec('import math, datetime as dt\nLAM=.5**(1/20)\n'+src[i:j].replace('SPEC = dict','SPEC = dict'),L.__dict__)
O={}
# --- the exact condition, found by asking the live function itself: flat book, trend on, brake on or off; lowest volatility at which it does NOT buy
def buys(asset,model,volyear,braked):
    d=volyear/math.sqrt(L.SPEC[asset]['ppy']); n=320; r=[]; 
    for k in range(n): r.append(d if k%2 else -d)
    p=[100.]
    for x in r: p.append(p[-1]*(1+x))
    L.signal=lambda a,q:True
    return L.decide(asset,model,p,0.,.8 if braked else 1.,1.,p)[3]>0
sig0=L.signal
for a in('btc','gold'):
    for m in(L.NEW,L.OLD):
        for b in(True,False):
            lo,hi=.05,5.
            for _ in range(40): x=(lo+hi)/2; lo,hi=(x,hi) if buys(a,m,x,b) else (lo,x)
            O[f'live {a}, {m}, brake {"on" if b else "off"}: no first purchase at yearly volatility of or above']=lo
L.signal=sig0
# --- live decide() run through history, four books; share of trend time locked out; against my engine and the bench
M=D.real(); p=M.p6[:-1]; W=np.zeros((4,M.n)); LK=np.zeros((4,M.n)); BR=LK.copy(); ON=LK.copy(); V=LK.copy()
for h in range(4):
    q=p[h::4]; held=0.; eq=pk=1.
    for t in range(M.n):
        if t: eq*=1+held*(q[t]/q[t-1]-1); pk=max(pk,eq)
        if t<31: continue
        on,v,w,new,_=L.decide('btc',L.NEW,list(q[max(0,t-300):t+1]),held,eq,pk); LK[h,t]=on and new==0; BR[h,t]=eq<.85*pk; ON[h,t]=on; V[h,t]=v*365**.5; held=new; W[h,t]=held
w2=np.stack([np.repeat(np.r_[0.,W[h]],4)[4-h:][:4*M.n] for h in range(4)]).mean(0); O['live function against bench, largest gap of holding']=float(np.abs(w2-D.mint(M)['wb']).max())
S=M.days>='2015-10-01'; S20=M.days>='2020-01-01'
for nm,s in(('since 2015',S),('since 2020',S20)):
    O[nm]=dict(share_of_trend_time_locked=float(LK[:,s].sum()/ON[:,s].sum()),of_which_brake_on=float((LK*BR)[:,s].sum()/LK[:,s].sum()),of_which_volatility_100_or_more=float((LK*(V>=1))[:,s].sum()/LK[:,s].sum()),share_of_days_brake_on=float(BR[:,s].mean()),share_of_days_volatility_100=float((V[:,s]>=1).mean()))
runs=[]
for h in range(4):
    x=np.diff(np.r_[0,LK[h]*S,0]); a=np.flatnonzero(x==1); b=np.flatnonzero(x==-1); runs+=[(int(b_-a_),str(M.days[a_].date()),h*6,float(V[h,a_:b_].min()),float(V[h,a_:b_].max()),float(BR[h,a_:b_].mean()),float(p[h::4][min(b_,M.n-1)]/p[h::4][a_]-1)) for a_,b_ in zip(a,b)]
R=pd.DataFrame(runs,columns='days from hour vol_low vol_high brake missed'.split()).sort_values('days',ascending=False); O['spells']=dict(count=len(R),median_days=float(R.days.median()),longest=R.head(8).round(3).to_dict('records'),mean_price_move_missed=float(R.missed.mean()))
print(json.dumps(clean(O),indent=1)); print(R.head(20).to_string())
# --- small volatility shift: near 100% the wished size sits at .20 itself; what else blocks: held but braked book cannot shrink or grow inside the band
save('q3_lock',O)
# --- Q9: the 200-day version (own engine)
Q={}
for nm,kw in {'MINT':dict(),'MINT repaired':dict(fix=True),'200-day':dict(ma=200),'200-day repaired':dict(ma=200,fix=True)}.items():
    B=[book(p[h::4],**kw) for h in range(4)]; wb=np.stack([np.repeat(np.r_[0.,b[0]],4)[4-h:][:4*M.n] for h,b in enumerate(B)]); lk=np.stack([b[1] for b in B]); bk=np.stack([b[2] for b in B]); lo=np.stack([b[3] for b in B]); on=np.stack([b[4] for b in B]); a=D.account(M,dict(wb=wb.mean(0),wg=D.gold_hold(M))); Q[nm]=(a,lk,on,bk,lo,wb)
    q={}
    for w,s in(('2015-10-01',S),('2020-01-01',S20)):
        z=a[w:]; q[w[:4]]=dict(ret=100*cagr(z),fall=100*mdd(z),locked=float(lk[:,s].sum()/on[:,s].sum()),locked_days_a_year=float(lk[:,s].sum()/4/(s.sum()/365)),both=float((bk*lo*on)[:,s].sum()/on[:,s].sum()),avg_hold=float(wb[:,np.repeat(s,4)].mean()))
    O2=q; Q[nm+'_']=q; print(nm,clean(q))
rf=D.rf(M); P={}
for a,b in(('MINT repaired','MINT'),('200-day repaired','200-day')):
    for w in('2015-10-01','2020-01-01'): P[f'{a} minus {b}, {w[:4]}']=paired(Q[a][0][w:],Q[b][0][w:],rf[w:])
print(clean(P)); save('q9_200day',dict(versions={k:v for k,v in Q.items() if k.endswith('_')},paired=P))
