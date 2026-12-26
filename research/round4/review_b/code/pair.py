# Claim 2: staked coin against a short contract with the exit rule T2b, 27 coins, from archive prices and funding. python3 pair.py [reward table json]
import sys; TAB=sys.argv[1] if len(sys.argv)>1 else None; sys.path.insert(0,'/home/user/mint/research/round4/review_b/code')
import launch as L; from launch import *
names='TIA INJ SUI APT SEI KAVA ROSE ICX IOTX ONE ZIL FTM GRT FLOW MINA AXL DYM HBAR LPT BAND CTK CELO QTUM VET NEO TON ZETA SAGA'.split()
sp=pd.read_parquet('/tmp/e8/raw/income/coins.parquet'); sc='s'; dc=[c for c in sp.columns if c in('date','t')][0]; sp[dc]=pd.to_datetime(sp[dc]); sp=sp[sp[dc]<CUT]; assert sp[dc].max()<CUT
tb=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0].pipe(pd.to_numeric,errors='coerce').ffill()/100
D1=d.set_index(['s','t']); RW=json.load(open(TAB)) if TAB else {}
def pair(k,m0=.25,cost=.0015,half=1.,lohi=(.04,-.04),rule=True):
    s=k+'USDT'
    x=sp[sp[sc].astype(str).isin([k,s])].set_index(dc).sort_index()
    if s not in D1.index.get_level_values(0) or not len(x): return None
    x=x[x.qv>0]; y=D1.loc[s]; j=pd.DataFrame(dict(sp=x.c,pc=y.c,ph=y.h)).dropna(); j=j[j.index>=max(x.index[0],y.index[0])+pd.Timedelta(days=30)]; j=j[j.index>='2021-12-31']
    if len(j)<60: return None
    ff=f[f.s==s].set_index('t').f; w7=[];l3=[]
    for t in j.index: q=ff[t-pd.Timedelta(days=6,hours=8):t+pd.Timedelta(hours=16)]; w7.append(q.sum()*365/7); l3.append(q.iloc[-3:].sum() if len(q) else 0)
    fday=F[s]; rf=np.array([tb.asof(t) for t in j.index]); rw=RW.get(k,{}); rwd=np.array([half*rw.get(str(t.year),0.) for t in j.index]); o=[];on=False;V=1.;u=mg=0.
    for i,(t,r) in enumerate(j.iterrows()):
        V0=V; q0=u
        if on: # day from the previous close to this close
            p=j.iloc[i-1]; gap=(t-j.index[i-1]).days; e_hi=mg-u*(r.ph-p.pc); sh=u*r.pc
            fu=float(fday[j.index[i-1]+DAY:t].sum())*u*p.pc
            if e_hi<=.03*u*r.ph: # forced closing at the high
                px=min(r.ph,(mg+u*p.pc)/(1.03*u)); mg=mg-u*(px-p.pc)-.01*u*px; V=u*r.sp*(1+rwd[i]/365*gap)*(1-cost)+mg; on=False;u=mg=0
            else:
                stake=u*r.sp*rwd[i]/365*gap; mg+=-u*(r.pc-p.pc)+fu; V=u*r.sp+mg+stake; mg+=stake
        elif i: V*=1+rf[i]*(t-j.index[i-1]).days/365
        e=(1-m0)*(w7[i]+rwd[i])-rf[i]; want=on
        if not rule: want=True
        else:
            if l3[i]<-.003 or e<lohi[1]: want=False
            elif e>lohi[0]: want=True
        if want and not on: u=(1-m0)*V/r.sp; k_=u*(r.sp+r.pc)*cost; mg=V-u*r.sp-k_; V-=k_; on=True
        elif on and not want: k_=u*(r.sp+r.pc)*cost; V-=k_; on=False;u=mg=0
        elif on:
            g=mg/(u*r.pc)
            if g<.15*m0/.25 or g>2*m0:
                n=(1-m0)*V/r.sp; k_=abs(n-u)*(r.sp+r.pc)*cost; V-=k_; mg=V-n*r.sp; u=n
        o.append((t,V/V0-1-(rf[i]*(t-j.index[i-1]).days/365 if i else 0),on))
    return pd.DataFrame(o,columns=['t','x','on']).set_index('t')
def sleeve(**k):
    P={n:pair(n,**k) for n in names}; P={a:b for a,b in P.items() if b is not None}; X=pd.DataFrame({a:b.x for a,b in P.items()}); x=X.mean(axis=1)['2022-01-01':]; e=x.groupby((x.index-x.index[0]).days//91).sum(); n=len(x)/365; ye={y:round(100*x[str(y)].sum(),1) for y in (2022,2023,2024,2025)}
    return '%.1f (%.1f) coins %d held %.0f%% years %s'%(100*x.sum()/n,100*e.std()*len(e)**.5/n,X.shape[1],100*np.mean([b.on.mean() for b in P.values()]),ye),X
for nm,k in (('25% margin',{}),('40% margin',dict(m0=.4)),('40% half reward',dict(m0=.4,half=.5)),('40% double cost',dict(m0=.4,cost=.003)),('60% margin',dict(m0=.6)),('25% always held',dict(rule=False)),('40% always held',dict(m0=.4,rule=False))): r,X=sleeve(**k); print(nm,r,'worst coins',(100*X.sum()).nsmallest(2).round(0).to_dict(),'best',(100*X.sum()).nlargest(2).round(0).to_dict(),flush=True)
