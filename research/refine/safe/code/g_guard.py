"""The guard module itself, run on real sources and on planted faults. Damage = gap in the account 90 days later, as in intel part d."""
from safelib import *; sys.path.insert(0,'/home/user/mint/research/refine/safe/guard'); from priceguard import Guard
M=real('actual'); wg0=gold_hold(M); p=M.p6; n4=len(p)-1; t6=M.t6; S_=f'{RAW}/refine_safe/'; O={}
cb=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True).close; bn=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',index_col=0,parse_dates=True).close
for s in(cb,bn): s.index=s.index+pd.Timedelta('1h')
db=pd.read_parquet(S_+'deribit_perp_1h.parquet').c; V=pd.DataFrame(dict(coinbase=cb[cb.index<=END],binance=bn[bn.index<=END],deribit=db)).reindex(t6); assert V.index.max()<=END
i0=int(np.flatnonzero(t6==pd.Timestamp('2018-08-15'))[0]); Vv=V.values
def q_(i,X=None): x=(Vv if X is None else X)[i]; return {k:(None if not np.isfinite(v) else float(v)) for k,v in zip(V.columns,x)}
def guard_run(a,b,X,seed=None):
    """guard on marks a..b-1; seed: earlier good prices"""
    g=Guard(); 
    for j in range(max(a-6,i0),a): g.raw[j]=q_(j); g.good[j]=seed[j]
    P=np.full(b-a,np.nan); ok=np.ones(b-a,bool)
    for j in range(a,b): r=g.update(j,q_(j,X)); P[j-a]=r.price; ok[j-a]=r.ok
    return P,ok,g
@njit(cache=True)
def bk(px,sig,vol,ok,force,band,cap,dd,cut):
    n=len(px); w=np.zeros(n); eq=pk=1.; h=0.
    for i in range(n):
        if i: eq*=1+h*(px[i]/px[i-1]-1); pk=max(pk,eq)
        if force[i]==force[i]: h=force[i]
        elif ok[i]:
            t=0.
            if sig[i]>0 and vol[i]==vol[i]: t=min(min(.4/(vol[i]*365**.5),1.)*(cut if eq<(1-dd)*pk else 1.),cap)
            if abs(t-h)>band or (t==0 and h>0): h=t
        w[i]=h
    return w
def hold(px,ok=None,force=None):
    """four books; ok False = keep; force[4, marks] = sizes already lived through"""
    x=px[:-1]; n=len(x); ok=np.ones(n,bool) if ok is None else ok; W=np.zeros((4,n)); S=np.full((4,n),np.nan)
    for h in range(4):
        z=x[h::4]; v=ewsd(np.r_[np.nan,z[1:]/z[:-1]-1]); s=np.zeros(len(z)); s[30:]=z[30:]>z[:-30]; f=np.full(len(z),np.nan) if force is None else force[h][h::4]
        w=bk(z,s,v,ok[h::4],f,.2,.85,.15,.5); S[h][h::4]=w; W[h]=np.repeat(np.r_[0.,w],4)[4-h:][:n]
    return W.mean(0),S
if __name__=='__main__':
    assert np.allclose(hold(p)[0],btc_hold(M)); acc=lambda w,wg=wg0: account(M,dict(wb=w,wg=wg)).values
    # ---- living with it
    P,ok,g=guard_run(i0,n4+1,None,{}); al=[(t6[t],a) for t,a in g.log]; ys=(n4-i0)/1460; base=p.copy(); gp=base.copy(); gp[i0:]=P; okf=np.ones(n4,bool); okf[i0:]=ok[:n4-i0]; d=acc(hold(gp,okf)[0])-acc(hold(p)[0]); D=pd.date_range('2015-10-01','2025-06-30'); e=pd.Series(d,D)['2018-09-01':]
    O['clean history, Aug 2018 on']=dict(marks=n4+1-i0,holds=int((~ok).sum()),holds_a_year=float((~ok).sum()/ys),alarms_a_year=len(al)/ys,hold_dates=[str(t6[i0+j]) for j in np.flatnonzero(~ok)][:12],alarms_by_source={k:sum(any(k in y for y in a) for _,a in al) for k in V},largest_gap_from_middle=float(100*(V.iloc[i0:].div(V.iloc[i0:].median(axis=1),axis=0)-1).abs().max().max()),MINT_on_guard_minus_plain=36500*float(e.mean()),error=se(e)); print(clean(O['clean history, Aug 2018 on'])); z=e['2020':]; O['clean history, Aug 2018 on']['since 2020']=[36500*float(z.mean()),se(z)]; x_=V.iloc[i0:].div(V.iloc[i0:].median(axis=1),axis=0)-1; O['clean history, Aug 2018 on']['largest gap since 2020 by source']={k:float(100*x_['2020':][k].abs().max()) for k in V}; O['clean history, Aug 2018 on']['kinds of alarm']={q:sum(any(q in y for y in a) for _,a in al) for q in("unchanged","no answer","middle","split")}; print(O['clean history, Aug 2018 on'])
    # ---- planted faults
    rng=np.random.default_rng(3); lo=int(np.flatnonzero(M.days>='2018-10-01')[0]); dates=rng.integers(lo,M.n-100,400); hrs=rng.integers(0,4,400); bd=M.days.get_indexer([pd.Timestamp('2015-10-01')])[0]; w0,_=hold(p); e0=np.cumprod(1+acc(w0)); wG,_=hold(gp,okf); eG=np.cumprod(1+acc(wG)); mainc=1
    def dmg(w,eb,d_): r=acc(w); e=np.cumprod(1+r); j0=max(d_-bd-1,0); j=min(d_-bd+90,len(e)-1); return 100*((e[j]/e[j0])/(eb[j]/eb[j0])-1)
    def su(x): a=np.abs(x); return dict(mean=float(a.mean()),worst_twentieth=float(np.sort(a)[-20:].mean()),worst=float(np.min(x)),touched=float((a>1e-6).mean()))
    fr=lambda L:(lambda X,i,c:X.__setitem__((slice(i,i+L),c),X[i-1,c])); mul=lambda x,L=1:(lambda X,i,c:X.__setitem__((slice(i,i+L),c),X[i:i+L,c]*x)); non=lambda L:(lambda X,i,c:X.__setitem__((slice(i,i+L),c),np.nan)); late=lambda L,k:(lambda X,i,c:X.__setitem__((slice(i,i+L),c),X[i-k:i-k+L,c].copy()))
    FA={'print x0.5':(mul(.5),1),'print x0.9':(mul(.9),1),'print x1.1':(mul(1.1),1),'print x10':(mul(10.),1),'10% low for a day':(mul(.9,4),4),'3% high for a week':(mul(1.03,28),28),'frozen a day':(fr(4),4),'frozen three days':(fr(12),12),'clock a day late, 30 days':(late(120,4),120),'no answer for a day':(non(4),4),'no answer for three days':(non(12),12)}
    for nm,(f,L) in FA.items():
        R={k:[] for k in('no guard','no guard, healed after a day','guard, one source','guard, two sources','guard, two sources, healed after a day','guard, all sources')}; stop=[]
        for d_,h in zip(dates,hrs):
            i=4*d_+h
            Y=np.c_[p]; X=Y.copy(); f(X,i,0); X=pd.Series(X[:,0]).ffill().values; w,S=hold(X); R['no guard'].append(dmg(w,e0,d_)); T=min(i+L+4,n4); F=S.copy(); F[:,T:]=np.nan; R['no guard, healed after a day'].append(dmg(hold(p,None,F)[0],e0,d_))
            for lab,cs in(('guard, one source',[1]),('guard, two sources',[1,0]),('guard, all sources',[0,1,2])):
                X=Vv[:min(i+L+8,n4+1)].copy(); [f(X,i,c) for c in cs]; b=min(i+L+8,n4+1); P2,ok2,_=guard_run(i,b,X,gp); q=gp.copy(); q[i:b]=P2; o2=okf.copy(); m=min(b,n4); o2[i:m]=ok2[:m-i]; w,S=hold(q,o2); R[lab].append(dmg(w,eG,d_))
                if len(cs)==2: stop.append((~ok2).any()); F=S.copy(); F[:,T:]=np.nan; R['guard, two sources, healed after a day'].append(dmg(hold(gp,okf,F)[0],eG,d_))
        O[nm]={k:su(np.array(v)) for k,v in R.items()}|dict(two_sources_stopped=float(np.mean(stop))); print(nm,{k:(round(v['mean'],3),round(v['worst'],1)) for k,v in O[nm].items() if isinstance(v,dict)},'stopped',O[nm]['two_sources_stopped'],flush=True)
    k=[x for x in FA]; O['average over the eleven faults']={c:[float(np.mean([O[x][c]['mean'] for x in k])),float(min(O[x][c]['worst'] for x in k))] for c in O[k[0]] if c!='two_sources_stopped'}; print(O['average over the eleven faults'])
    # ---- gold
    G=gold_long(); G=G[G.dec.eq(True)].px; gl=pd.read_csv(f'{RAW}/b1/GLD.csv',parse_dates=['date']).set_index('date').close; px=pd.read_parquet(S_+'paxg_1h.parquet').c; x=px.reindex(px.index[px.index.hour==21]); x.index=x.index.normalize(); Q=pd.DataFrame(dict(future=G,fund=gl,token=x))['2020-09-01':'2025-06-30']; Q=Q[Q.future.notna()]; days=list(Q.index)
    def grun(Q):
        g=Guard('move'); o=[g.update(d,{c:(None if not np.isfinite(v) else float(v)) for c,v in zip(Q.columns,r)}) for d,r in zip(days,Q.values)]; return np.array([z.price for z in o]),np.array([z.ok for z in o]),g
    P,okk,g=grun(Q); y=len(days)/252; rel=P/Q.future.values/(P[0]/Q.future.values[0]); O['gold, clean, Sept 2020 on']=dict(sessions=len(days),holds=int((~okk).sum()),alarms_a_year=len(g.log)/y,hold_days=[str(days[j].date()) for j in np.flatnonzero(~okk)][:8],guard_level_over_future_range=[float(rel.min()),float(rel.max())])
    def gmint(P_,ok_):
        m=NS(**vars(M)); m.pg=M.pg.copy(); s=pd.Series(P_*(Q.future.values[0]/P_[0]),Q.index).reindex(M.days).ffill(); k_=s.notna().values; m.pg[k_]=s.values[k_]; m.dec=M.dec.copy(); bad=pd.DatetimeIndex([d for d,o in zip(days,ok_) if not o]); m.dec[M.days.isin(bad)]=False; return gold_hold(m)
    gw=gmint(P,okk); dd_=pd.Series(acc(w0,gw)-acc(w0),D)['2020-09-01':]; O['gold, clean, Sept 2020 on']|=dict(MINT_on_guard_minus_plain=36500*float(dd_.mean()),error=se(dd_)); print(clean(O['gold, clean, Sept 2020 on'])); eb=np.cumprod(1+acc(w0,gw))
    gi=rng.integers(20,len(days)-80,100)
    for nm,fa in {'x0.9':.9,'x1.1':1.1,'x10':10.,'missing':np.nan}.items():
        a1,a2=[],[]
        for j in gi:
            d_=M.days.get_loc(days[j]); 
            if fa==fa:
                z=Q.future.values.copy(); z[j]*=fa; pp=np.array(z); a1.append(dmg2:=(lambda r:100*((r[min(d_-bd+90,len(r)-1)]/r[d_-bd-1])/(E1[min(d_-bd+90,len(r)-1)]/E1[d_-bd-1])-1))(np.cumprod(1+acc(w0,gmint(pp,np.ones(len(pp),bool)))))) if (E1:=np.cumprod(1+acc(w0,gmint(Q.future.values,np.ones(len(days),bool))))) is not None else None
            q=Q.copy(); q.iloc[j,0]=q.iloc[j,0]*fa; P3,o3,_=grun(q); r=np.cumprod(1+acc(w0,gmint(P3,o3))); jj=min(d_-bd+90,len(r)-1); a2.append(100*((r[jj]/r[d_-bd-1])/(eb[jj]/eb[d_-bd-1])-1))
        O['gold future '+nm]=dict(no_guard=su(np.array(a1)) if a1 else None,guard=su(np.array(a2))); print('gold',nm,clean(O['gold future '+nm]))
    save('guard',O)
