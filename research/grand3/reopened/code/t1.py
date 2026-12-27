"""DIR-H1: the old weekly trend rule (fault25 t_trend.py: score, calls, weekly, book) unchanged on coin contracts. usage: t1.py power | real"""
from lib import *
NOT={'BTCUSDT','USDCUSDT','BTCDOMUSDT','DEFIUSDT','BLUEBIRDUSDT','FOOTBALLUSDT','BTCSTUSDT'}
def ewv(r,hl=20,mp=20): return (r**2).ewm(halflife=hl,min_periods=mp).mean()**.5
def load():
    d=pd.read_pickle(R+'panel.pkl');P=d['P'];c=P['c'];dead=(P['h']==P['c'])&(P['o']==P['c'])&(c.diff()==0);c=c.mask(dead)
    cols=[s for s in c if s not in NOT];c=c[cols];c=c.ffill(limit=5).where(c.bfill().notna())                    # holes of the archive only, not after the last trade
    r=c.pct_change(fill_method=None);r=r.where(r<2,0.).clip(lower=-.95);r=r.where(c.notna()&c.shift(1).notna())
    mem=pd.read_pickle(R+'mem.pkl')[cols];F=d['F'][cols];S=d['S'];ix=pd.date_range('2017-08-17',c.index[-1]);full=pd.DataFrame(index=ix,columns=cols,dtype=float)
    for s in cols:                                                                                              # before a contract existed the signal reads the coin itself
        x=c[s].reindex(ix);a=x.first_valid_index()
        if s in d['map'] and a is not None:
            y=S[d['map'][s]].reindex(ix).ffill(limit=3)
            if a in y and y[a]>0: x[:a]=(y*x[a]/y[a])[:a]
        full[s]=x
    k=d['cost'];h=k.pivot(index='m',columns='sym',values='half_bp').reindex(columns=cols);hb=h.copy();hb.index=pd.to_datetime(hb.index);hb=hb.reindex(c.index,method='ffill');hb=hb.T.fillna(hb.median(axis=1)).T.fillna(1.)/1e4
    return c,r,F.fillna(0),mem,full,hb
def score(p,ks=(28,91,182)):
    lp=np.log(p);s=lp.diff().rolling(60,min_periods=60).std();return sum((lp.diff(k)/(s*k**.5)).clip(-3,3) for k in ks)/len(ks)
def calls(S): a=S.abs();return np.sign(S).where(a>=a.expanding(250).quantile(.4).shift(1),0.).where(S.notna())
def book(sig,r,F,mem,hb,ks=(0,1,2),late=0):
    """as fault25: 10% swing a coin, cap 1.5, set on Mondays, average over live coins, whole book to 10% with past days. New: member of last month's top 100, fee .05% + half spread, funding, and costs on the final size, daily scaling included"""
    v=ewv(r);u=(.10/365**.5/v).clip(upper=1.5);nxt=mem.shift(-1).fillna(method='ffill').astype(bool) if 0 else mem
    w=(sig*u).where(r.notna()&nxt);w=w[w.index.dayofweek==0].reindex(w.index).ffill(limit=6);live=w.notna()&r.notna();h=w.fillna(0).shift(1+late).fillna(0);rr=r.fillna(0);n=live.sum(axis=1);n=n.where(n>=3)
    g=(h*(rr-F)).where(live,0).sum(axis=1)/n;p=g.dropna();q=(.10/365**.5/np.maximum(ewv(p,60,60),p.expanding(60).std()).shift(1)).clip(upper=20);H=h.where(live,0).div(n,axis=0).mul(q,axis=0).fillna(0);tc=(H.diff().abs()*(.0005+hb.reindex(columns=H.columns))).sum(axis=1)
    G=(H*(rr-F)).sum(axis=1);i=q.dropna().index;return {k:(G-k*tc)[i] for k in ks},H,n
if __name__=='__main__':
    c,r,F,mem,full,hb=load();S=score(full);C=calls(S).reindex(c.index);print('contracts ever in',int(mem['2022':].any().sum()),'with a call on Mondays since 2022, mean',round(float((C.notna()&mem)['2022':].sum(axis=1).mean()),1),flush=True)
    if sys.argv[1]=='power':
        g=np.random.default_rng(1);sg=[];sm=[];ss=[]
        for i in range(40):                                          # calls moved in time by 200 to 1,400 days round the clock, and every coin's sign drawn anew: no information left
            k=int(g.integers(200,1400));z=pd.DataFrame(np.roll(C.values,k,0)*g.choice([-1,1],C.shape[1]),C.index,C.columns);z=z.where(C.notna());P,H,n=book(z,r,F,mem,hb,(0,));x=P[0];q=sr(x[A:]);o,_=overlay(x);sg.append(o['gain']);sm.append(o['se']);ss.append(q['sr'])
        se=float(np.std(sg));o=dict(null_gain_mean=np.mean(sg),null_gain_sd=se,mean_boot_se=np.mean(sm),null_sr_mean=np.mean(ss),null_sr_sd=np.std(ss))
        for nm,e in(('full old gain 1.11',1.11),('half .55',.55),('old rule since 2022, about .35',.35)): o['power for '+nm]=float(st.norm.sf(1.645-e/max(se,np.mean(sm))))
        rr=r+(np.sign(C).shift(1).ffill(limit=6)*ewv(r).shift(1)*.03).fillna(0);P,_,_=book(C,rr,F,mem,hb);o['planted: every called coin drifts .03 of a daily swing a day']=dict(own=sr(P[1][A:]),beside=overlay(P[1])[0]) if 0 else dict(gain_in_own_sr_over_unplanted=round(sr(P[0][A:])['sr']-sr(book(C,r,F,mem,hb)[0][0][A:])['sr'],2))
        print(json.dumps(o,indent=1,default=float));json.dump(o,open(O+'t1_power.json','w'),indent=1,default=float)
    if sys.argv[1]=='real':
        X={};P,H,n=book(C,r,F,mem,hb);x=P[1];g,acc=overlay(x);X['REGISTERED gain beside MINT, equal swing, since 2022']=g;X['own reward for risk']={k:sr(P[k][A:]) for k in P};X['own points a year at 10% swing']=mean(x[A:]);X['doubled costs, gain']=overlay(P[2])[0]['gain'];X['no costs, gain']=overlay(P[0])[0]['gain'];X['half effect, gain']=overlay(x,half=.5)[0];X['by year, points of the book']={str(y):round(100*float(v.sum()),1) for y,v in x[A:].groupby(x[A:].index.year)}
        e=overlay(x)[1]-M[A:];X['by year, gain beside MINT']={str(y):round(100*float(v.sum()),2) for y,v in e.groupby(e.index.year)}
        rr=r.fillna(0);price=(H*rr).sum(axis=1)[A:];fund=-(H*F).sum(axis=1)[A:];cost=x[A:]-price-fund;L_=(H.clip(lower=0)*(rr-F)).sum(axis=1)[A:];S_=(H.clip(upper=0)*(rr-F)).sum(axis=1)[A:];X['parts, points a year']=dict(price=mean(price),funding=mean(fund),costs=mean(cost)['pts'],long_side=mean(L_),short_side=mean(S_),turnover_a_year=round(float(H.diff().abs().sum(axis=1)[A:].mean()*365),1),gross_size=round(float(H.abs().sum(axis=1)[A:].mean()),2),net_size=round(float(H.sum(axis=1)[A:].mean()),2),coins=round(float(n[A:].mean()),0))
        P2,_,_=book(C,r,F,mem,hb,(1,),late=1);X['one day later']=sr(P2[1][A:]);P3,_,_=book(C.clip(lower=0),r,F,mem,hb,(1,));X['long only']=dict(sr(P3[1][A:]),beside=overlay(P3[1])[0]);P4,_,_=book(np.sign(S).reindex(c.index),r,F,mem,hb,(1,));X['always in']=sr(P4[1][A:]);P5,_,_=book((S.notna()*1.).where(S.notna()).reindex(c.index),r,F,mem,hb,(1,));X['always long']=sr(P5[1][A:])
        b=x[A:].nlargest(10);X['without best ten days, own']=sr(x[A:].drop(b.index));X['contracts used since 2022']=int((H[A:]!=0).any().sum());last=c.apply(lambda s:s.last_valid_index());dead=last[last<'2025-06-25'].index;X['dead contracts among them']=int((H.loc[A:,dead]!=0).any().sum())
        z=(H*(rr-F))[A:];X['ten best contracts, points a year']={k:round(v,2) for k,v in (100*z.sum()/3.5).nlargest(10).items()};B=r['ETHUSDT'];X['link with a mean coin']=round(float(np.corrcoef(x[A:],r.where(mem).mean(axis=1)[A:].fillna(0))[0,1]),2)
        pc=np.linalg.eigvalsh(np.nan_to_num((np.sign(H[A:].shift(0))*rr[A:]).loc[:,(H[A:]!=0).mean()>.3].corr().values));X['independent bets among the coins held']=round(float(pc.sum()**2/(pc**2).sum()),1)
        X['since start 2021, own, partly seen']=sr(x['2021':]);x.to_csv(R+'t1.csv');print(json.dumps(X,indent=1));json.dump(X,open(O+'t1.json','w'),indent=1)
