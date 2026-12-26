"""Money parked in funding pairs only while the known rate pays. usage: fund.py check | power | real"""
from t1 import *
def learner30():
    I='/home/user/w/data/raw/income/';f=pd.read_parquet('/home/user/w/data/p226c2/mind/funding.parquet');co=set(pd.read_parquet(I+'coins.parquet',columns=['s']).s);pp=set(pd.read_parquet(I+'perp.parquet',columns=['s']).s);f['d']=pd.to_datetime(f.t,unit='s').dt.floor('D');first=f.groupby('s').d.min().sort_index().sort_values(kind='stable');return [s for s in first.index if s in co and s in pp][:30]
def pairs():
    d=pd.read_pickle(R+'panel.pkl');P=d['P'];c=P['c'];ix=c.index;dead=(P['h']==P['c'])&(P['o']==P['c'])&(c.diff()==0);c=c.mask(dead);mem=pd.read_pickle(R+'mem.pkl');cols=[s for s in c if s in d['map'] and s not in NOT-{'BTCUSDT'}]
    s=pd.DataFrame({k:d['S'][d['map'][k]].reindex(ix) for k in cols});sv=pd.DataFrame({k:d['SV'][d['map'][k]].reindex(ix) for k in cols});s=s.ffill(limit=5).where(s.bfill().notna());c=c[cols];h=P['h'][cols]
    gap=c.isna()&c.ffill(limit=5).notna()&c.bfill(limit=5).notna();c=c.where(~gap,c.ffill(limit=5)*s/s.where(~gap).ffill(limit=5))       # five days missing in the archive for 38 contracts (26-28 Feb, 1-2 Apr 2022): contract moved with its coin
    ok=c.notna()&s.notna();rp=c.pct_change(fill_method=None);rs=s.pct_change(fill_method=None);hi=(h/c.shift(1)-1).where(~gap).fillna(rp);liq=(sv.rolling(30,min_periods=20).median().shift(1)>=1e6)
    hb=d['cost'].pivot(index='m',columns='sym',values='half_bp').reindex(columns=cols);hb.index=pd.to_datetime(hb.index);hb=hb.reindex(ix,method='ffill');hb=hb.T.fillna(hb.median(axis=1)).T.fillna(1.)/1e4
    return dict(c=c,s=s,rp=rp,rs=rs,hi=hi,F=d['F'][cols],ok=ok,mem=mem[cols],liq=liq,hb=hb,rank=None,U=d['U'])
def coin(x,k,enter,leave,late=1,kc=1.,band=.10,ff=1.,sig=None,sz=.75):
    """one account for one coin: 75% coin, same amount sold as contract, 25% margin in dollars without interest. Extra over T-bills a day, state"""
    rs,rp,hi,f=[x[a][k].values for a in('rs','rp','hi','F')];tb=TB.reindex(x['c'].index).values;r7=pd.Series(f if sig is None else sig[k].values).rolling(7,min_periods=7).mean().values*365;can=(x['mem'][k]&x['ok'][k]&x['liq'][k]).values;ok=x['ok'][k].values;f=np.nan_to_num(f)*ff;cst=(.0015+2.5*x['hb'][k].values)*kc
    n=len(rs);o=np.zeros(n);on=np.zeros(n);hit=np.zeros(n);q=0.;m=0.;st_=False;f7=r7*ff
    for t in range(1,n):
        j=t-1-late
        if j>=0 and np.isfinite(r7[j]): st_=can[t-1] and (f7[j]>leave(tb[j]*365) if st_ else f7[j]>enter(tb[j]*365))
        else: st_=False
        fee=0.
        if not(ok[t-1] and ok[t] and np.isfinite(rs[t]) and np.isfinite(rp[t])):       # no price today: the pair was closed at the last price
            if q: o[t]-=q*cst[t-1];q=0.
            continue
        if q and not st_: fee+=q*cst[t-1];q=0.
        elif st_ and (q==0 or abs(q/sz-1)>band): fee+=abs(sz-q)*cst[t-1];q=sz;m=1-sz
        if q:
            on[t]=1;w=q+m;lim=m/q-.025                                                   # the contract is closed by the exchange when the margin is down to 2.5% of its size
            if hi[t]>=lim: g=q*(rs[t]-lim+f[t])-q*(.005+cst[t]);hit[t]=1;q=0.
            else: g=q*(rs[t]-rp[t]+f[t]);m+=q*(f[t]-rp[t]);q*=1+rs[t]
            o[t]=g-w*tb[t]-fee
        else: o[t]=-fee
    return o,on,hit
RULE=dict(L=(lambda b:b+.05/.75,lambda b:b),F=(lambda b:max(.10,b),lambda b:b),hold=(lambda b:-9.,lambda b:-9.))
def run(x,cols,rule,elig=None,**k):
    e,l=RULE[rule];Q={c:coin(x,c,e,l,**k) for c in cols};ix=x['c'].index;y=pd.DataFrame({c:Q[c][0] for c in cols},ix);on=pd.DataFrame({c:Q[c][1] for c in cols},ix);hit=pd.DataFrame({c:Q[c][2] for c in cols},ix)
    el=(x['mem']&x['ok']&x['liq'])[cols] if elig is None else elig;N=el.sum(axis=1).clip(lower=10);return y.sum(axis=1)/N,on.sum(axis=1)/N,hit,y,on
if __name__=='__main__':
    x=pairs();L30=learner30();print('learner 30',L30);new=[c for c in x['c'] if c not in L30 and x['mem'][c].any()];el=(x['mem']&x['ok']&x['liq']);print('new coins',len(new),'eligible a day since 2022',round(float(el.loc[A:,new].sum(axis=1).mean()),1),'in 2020-21',round(float(el.loc['2020-09':'2021-12',new].sum(axis=1).mean()),1),'learner coins eligible',round(float(el.loc[A:,[c for c in L30 if c in el]].sum(axis=1).mean()),1))
    if sys.argv[1]=='check':
        d=(x['rs']-x['rp']).where(el);z=d.stack();z=z[z.abs()>.08];pd.set_option('display.width',200)
        for (t_,k),v in z.items(): print(t_.date(),k,'spot %.3f contract %.3f high %.3f'%(x['rs'][k][t_],x['rp'][k][t_],x['hi'][k][t_]))
    if sys.argv[1]=='power':
        old=[c for c in L30 if c in el];o={}
        for ru in RULE:
            y,on,hit,_,_=run(x,old,ru);o[ru]=dict(mean(y[A:]),in_share=round(float(on[A:].mean()),2),hits=int(hit[A:].values.sum()),y2021=round(100*float(y['2021'].sum()),1));y0=run(x,old,ru,late=0)[0];o[ru]['no_delay']=mean(y0[A:])
        a,b=run(x,old,'L')[0],run(x,old,'F')[0];o['L-F']=mean((a-b)[A:]);print(json.dumps(o,indent=0));json.dump(o,open(O+'fund_seen30.json','w'),indent=1)
        g=np.random.default_rng(2);N_=[];E=[]
        for i in range(12):
            k=int(g.integers(200,1200));sg=x['F'][old].copy();sg[:]=np.roll(sg.values,k,0)[:,g.permutation(len(old))];y=run(x,old,'L',sig=sg)[0];N_.append(mean(y[A:])['pts'])
        x2=dict(x);on=run(x,old,'L')[4];x2['F']=x['F'].copy();x2['F'][old]=x['F'][old]+on.values*.05/365;p=run(x2,old,'L',sig=x['F'])[0];o['negative control: signal of another coin at another time']=[round(float(np.mean(N_)),2),round(float(np.std(N_)),2)];o['planted 5% more funding while in']=dict(found=round(mean(p[A:])['pts']-o['L']['pts'],2),expected=round(.75*5*o['L']['in_share'],2));print(o['negative control: signal of another coin at another time'],o['planted 5% more funding while in']);json.dump(o,open(O+'fund_seen30.json','w'),indent=1)
    if sys.argv[1]=='real':
        X={};SE={};rk=pd.DataFrame(999,x['c'].index,x['c'].columns)
        for m_,v in x['U'].items():
            w=pd.Timestamp(m_);i=rk.index[(rk.index>=w)&(rk.index<w+pd.DateOffset(months=1))]
            for a,_,q in v:
                if a in rk: rk.loc[i,a]=q
        for ru in RULE:
            y,on,hit,yy,oo=run(x,new,ru);SE[ru]=y;b=y[A:];y2=run(x,new,ru,kc=2.)[0];X[ru]=dict(mean(b),in_share=round(float(on[A:].mean()),2),used_up_margins=int(hit[A:].values.sum()),worst_fall_of_extra=fall(b),doubled_costs=mean(y2[A:]),no_delay=mean(run(x,new,ru,late=0)[0][A:]),half_the_funding=mean(run(x,new,ru,ff=.5)[0][A:]),by_year={str(a):round(100*float(v.sum()),2) for a,v in y['2020-03':].groupby(y['2020-03':].index.year)})
            lo=rk[new]>50;X[ru]['ranks 51 to 100 only']=mean((yy.where(lo,0).sum(axis=1)/(el[new]&lo).sum(axis=1).clip(lower=10))[A:]);X[ru]['money earned while in, % a year over T-bills']=round(36500*float(yy[A:].sum().sum()/max(oo[A:].sum().sum(),1)),2)
            t_=yy[A:].sum()*100;X[ru]['worst five coins, points of their own money']={k:round(v,1) for k,v in t_.nsmallest(5).items()}
            y.to_csv(R+f'fund_{ru}.csv')
        X['REGISTERED T3, L over T-bills']=mean(SE['L'][A:]);X['REGISTERED T4, L less F']=mean((SE['L']-SE['F'])[A:]);X['L less F, 2020-09 to 2021, not registered']=mean((SE['L']-SE['F'])['2020-09':'2021-12'],30)
        def moved(y,sh,half):
            m=M[A:];tb=TB[m.index];q=y.reindex(m.index);q=q-(1-half)*q.mean();n=(1-sh)*m+sh*(tb+q);e=m-tb;k=(n-tb).std()/e.std();d=n-tb-k*e;return dict(mean(d),raw_change=round(36500*float((n-m).mean()),2),fall_new=fall(n),fall_thinned_mint=fall(tb+k*e))
        for ru in('L','F'): X[f'MINT, 20% of money moved into {ru}, against MINT thinned with T-bills']={str(h):moved(SE[ru],.2,h) for h in(1.,.5)}
        # why: does the rate last?
        r7=(x['F'].rolling(7,min_periods=7).mean()*365)[new];fw=(x['F'].iloc[::-1].rolling(30,min_periods=30).mean().iloc[::-1].shift(-2)*365)[new];nw=(r7>r7.shift(1)*0+TB.reindex(r7.index).values[:,None]*365+.05/.75)&el[new];st_=nw&~nw.shift(1).fillna(False).astype(bool);X['at entry since 2022']=dict(entries=int(st_[A:].values.sum()),rate_seen=round(100*float(r7.where(st_)[A:].stack().median()),1),rate_of_next_30_days=round(100*float(fw.where(st_)[A:].stack().median()),1),needed_for_30_days=round(100*float((TB[A:].mean()*365/.75)+2*(.0015+2.5*x['hb'].where(st_)[A:].stack().mean())*365/30),1))
        print(json.dumps(X,indent=1));json.dump(X,open(O+'fund.json','w'),indent=1)
