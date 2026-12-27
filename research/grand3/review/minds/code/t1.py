"""Own rebuild of the learner's T1, the 3-year rule and T3 from the words of PLAN.md. Month-end calendar, dense daily matrices. usage: python t1.py
Share anomalies are built again from the raw library file; for the 4 other families the income series (before scaling, admission, rules) is taken from the team's file."""
import numpy as np,pandas as pd,pickle,json
D='/home/user/w/data/r3/learner/';END=pd.Timestamp('2025-07-01')
TH={'Momentum':.35,'Quality':.1,'Profitability':.1,'Low Risk':.25,'Profit Growth':.3,'Seasonality':.9,'Short-Term Reversal':.9}
DEV={'Value':.06,'Investment':.05,'Debt Issuance':.05,'Size':.03,'Accruals':.07,'Low Leverage':.05}
YRS=dict(cop_at=2016,op_at=2016,gp_atl1=2013,iskew_capm_21d=2016,iskew_hxz4_21d=2016,ivol_capm_21d=2006,ivol_hxz4_21d=2006,niq_at_chg1=2012,niq_be_chg1=2012,ope_bel1=2015,saleq_gr1=2012)
def raw(themes,cost=1.):
    p=pd.read_parquet(D+'jkp/usa.parquet').astype(float);p=p[(p.index>='1950')&(p.index<END)];lab=pd.read_csv(D+'jkp/lab.csv').set_index('characteristic').cluster
    m=pd.read_csv(D+'jkp/mkt.csv',index_col='date',parse_dates=True).ret.reindex(p.index).fillna(0);d=pd.read_excel(D+'jkp/det.xlsx');d=d[d.abr_jkp.notna()].drop_duplicates('abr_jkp').set_index('abr_jkp').cite.astype(str).str.extract(r'((?:19|20)\d\d)')[0]
    o=[]
    for n in p:
        t=lab[n]
        if t not in themes: continue
        x=p[n].dropna();mm=m[x.index];b=(x.rolling(750,min_periods=250).cov(mm)/mm.rolling(750,min_periods=250).var()).shift(2)
        o.append((n,t,(x-b*mm).dropna()-cost*(themes[t]*4*12*.001+.005)/252,.002,252,int(YRS.get(n) or d.get(n))))
    return o
def other():
    return [(x['name'],x['fam'],x['r'],x['open'],x['A'],None) for x in pickle.load(open('/home/user/w/run/r3/learner/conf.pkl','rb')) if x['fam'] not in TH]
def income(r,open_,A,fam):
    r=r[r.index<END];s=r.rolling(250,min_periods=250 if A==252 else 90).std().shift(2)
    if fam=='coin funding': s=s.clip(lower=.05/A**.5)
    z=(r/s).replace([np.inf,-np.inf],np.nan).dropna();n=len(z);k=np.arange(1,n+1);v=z.values;t=v.cumsum()/k/np.sqrt(np.maximum((v**2).cumsum()/k-(v.cumsum()/k)**2,1e-12))*np.sqrt(k)
    i=pd.Series(z.index.to_period('M'));last=(i!=i.shift(-1)).values;ok=np.flatnonzero(last&(k>=(5 if A==252 else 2)*A)&(t>=2));return z,(open_/s)[z.index],(ok[0]+2 if len(ok) and ok[0]+2<n else -1)
G=np.arange(-4,8.01,.25)
def prior(): f=lambda m,s:(lambda x:x/x.sum())(np.exp(-.5*((G-m)/s)**2));return .5*f(-.2,.35)+.5*f(.8,.5)
def belief(z,A):                                        # plain numpy, one step a day
    P0=prior();p=P0.copy();h=.1/A;g=G/A**.5;v=np.clip(z,-4,4);L=np.exp(-.5*(v[:,None]-g)**2);e=np.empty(len(v));q=np.empty(len(v))
    for t in range(len(v)): p=((1-h)*p+h*P0)*L[t];p/=p.sum();e[t]=p@G;q[t]=p[G<=0].sum()
    return e,q
def lastavg(z,A,Y):
    c=np.r_[0,z.cumsum()];n=np.arange(1,len(z)+1);k=int(Y*A) if Y else 10**9;return np.where(n>=k,(c[1:]-c[np.maximum(n-k,0)])/np.minimum(n,k),c[1:]/n)*A**.5
def prep(items):
    I=[]
    for n,f,r,o,A,y in items:
        z,k,a=income(r,o,A,f)
        if a>0: I.append(dict(n=n,f=f,z=z,k=k,a=a,A=A,y=y))
    return I
def monthly(I,score,cap=3.,mode='share',mult=1.,every=1,pub=None,lag=2):
    """family weights set at the last day of a month from scores two days old; equal share 1; mode hold/share/stop/top"""
    fam=sorted({x['f'] for x in I});out={};tw={}
    for f in fam:
        X=[x for x in I if x['f']==f];cal=X[0]['z'].index
        for x in X[1:]: cal=cal.union(x['z'].index)
        Z=pd.DataFrame({x['n']:x['z'].iloc[x['a']:] for x in X}).reindex(cal);K=pd.DataFrame({x['n']:x['k'] for x in X}).reindex(cal)
        S=pd.DataFrame({x['n']:pd.Series(score(x),x['z'].index).shift(lag).iloc[x['a']:] for x in X}).reindex(cal)
        if pub is not None:
            for x in X:
                if x['y']: Z.loc[(cal.year<=x['y']) if pub=='after' else (cal.year>x['y']),x['n']]=np.nan
            S=S.where(Z.notna())
        on=Z.notna()
        if mode=='hold': W=on.astype(float)
        elif mode=='stop': W=(S>0).astype(float).where(on)
        else:
            s=S.clip(lower=0).where(on);W=s.div(s.mean(axis=1).clip(lower=1e-9),axis=0).clip(upper=cap) if mode=='share' else (S.rank(axis=1,pct=True)>.5).astype(float).where(on);W=W.div(W.mean(axis=1).clip(lower=1e-9),axis=0) if mode=='top' else W
        if mode in('share','top'):
            mm=pd.Series(cal.to_period('M'),cal);ch=((mm!=mm.shift())&(mm.dt.month%every==0 if every>1 else mm!=mm.shift()));new=on&~on.shift(1,fill_value=False);W=W.where(new|ch.values[:,None]).ffill().where(on)
        W=W.where(on);t=(W.fillna(0)-W.shift(1).fillna(0)).abs().where(on);first=on&~on.shift(1,fill_value=False);t=t.mask(first,(W-1).abs())       # both books buy the first unit
        A=X[0]['A'];y=(10/A**.5*(W*Z-mult*t*K)).resample('MS').sum(min_count=1);out[f]=y.mean(axis=1);tw[f]=float(t.sum().sum()/on.sum().sum()*A)
    P=pd.DataFrame(out);return P,tw
def se(d,L=12,B=4000,seed=7):
    v=d.dropna().values;n=len(v);r=np.random.default_rng(seed);i=(r.integers(0,n,(B,-(-n//L)))[:,:,None]+np.arange(L))%n;m=v[i.reshape(B,-1)[:,:n]].mean(1)*12;return [round(v.mean()*12,2),round(m.std(),2)]
def sr(b): return round(float(b.mean()/b.std()*12**.5),2)
if __name__=='__main__':
    O={};R=raw(TH);I=prep(R+other());print(len(I))
    for x in I: x['e']=belief(x['z'].values,x['A'])[0]
    SC={'filter':lambda x:x['e'],'3y':lambda x:lastavg(x['z'].values,x['A'],3),'1y':lambda x:lastavg(x['z'].values,x['A'],1),'5y':lambda x:lastavg(x['z'].values,x['A'],5),'all':lambda x:lastavg(x['z'].values,x['A'],None)}
    H,_=monthly(I,SC['3y'],mode='hold');bk=lambda P:P.mean(axis=1).dropna();h=bk(H);O['HOLD']=[round(h.mean()*12,2),sr(h)];sl={'all':slice(None),'to 1989':slice(None,'1989'),'1990-2002':slice('1990','2002'),'2003 on':slice('2003',None),'2010 on':slice('2010',None),'2015 on':slice('2015',None)}
    B={}
    def go(k,P,h=h,H=H):
        b=bk(P);B[k]=b;d=(b-h).dropna();adj=(b*h.std()/b.std()-h).dropna();O[k]=dict(points=round(b.mean()*12,2),sharpe=sr(b),swing_ratio=round(b.std()/h.std(),2),less_hold={s:se(d[v]) for s,v in sl.items() if len(d[v])>24},at_HOLD_swing={s:se((b[v]*h[v].std()/b[v].std()-h[v]).dropna()) for s,v in sl.items() if len(d[v])>24},by_family={f:se((P[f]-H[f]).dropna()) for f in P});print(k,json.dumps({a:c for a,c in O[k].items() if a!='by_family'}),flush=True)
    for s in SC: go('share '+s,monthly(I,SC[s])[0])
    P,t=monthly(I,SC['3y'],every=3);go('share 3y, quarterly',P);O['turnover a year, units per income, 3y quarterly']=t
    P,t=monthly(I,SC['filter']);O['turnover a year, filter monthly']=t
    go('stop filter',monthly(I,SC['filter'],mode='stop')[0]);go('top half by 3y',monthly(I,SC['3y'],mode='top')[0]);go('top half by 1y',monthly(I,SC['1y'],mode='top')[0])
    go('share filter, later by 21 days',monthly(I,SC['filter'],lag=23)[0]);go('share 3y, later by 21 days',monthly(I,SC['3y'],lag=23)[0]);go('share 3y, skip last year',monthly(I,lambda x:pd.Series(lastavg(x['z'].values,x['A'],3)).shift(x['A']).bfill().values)[0])
    for w in('before','after'):
        Q,_=monthly(I,SC['3y'],mode='hold',pub=w);hh=bk(Q[[f for f in Q if f in TH]]);O['HOLD, anomalies '+w+' publication']=[round(hh.mean()*12,2),sr(hh)]
        for s in('filter','3y'):
            P,_=monthly(I,SC[s],pub=w);b=bk(P[[f for f in P if f in TH]]);O[f'share {s}, anomalies {w} publication']=dict(points=round(b.mean()*12,2),sharpe=sr(b),less_hold=se((b-hh).dropna()),at_HOLD_swing=se((b*hh.std()/b.std()-hh).dropna()));print(w,s,O[f'share {s}, anomalies {w} publication'])
    for m in(2,4):
        Hm,_=monthly(I,SC['3y'],mode='hold',mult=m)
        for s in('filter','3y'): O[f'share {s}, switching cost x{m}']=se((bk(monthly(I,SC[s],mult=m)[0])-bk(Hm)).dropna());print(m,s,O[f'share {s}, switching cost x{m}'])
    pickle.dump((I,B,h,H),open('/home/user/w/run/r3/rev_minds/t1.pkl','wb'));json.dump(O,open('../out/t1.json','w'),indent=1)
