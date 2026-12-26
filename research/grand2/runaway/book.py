"""The book. Rules: N = NO bid 40 cents under (day in the name); U = the same for names without a day; R3 = 2 cent bids on both sides (from the earlier team). One rule an event: whoever fills first keeps the event.
Cash: every waiting bid is paid for in advance; all orders are cut in the same proportion when cash is short. Profit is booked on the closing day."""
from robust import get
from eng import *
import heapq
from r3b import frozenR3
YRS={'A':('2021-07-01','2024-06-30'),'B':('2024-07-01','2024-12-31'),'C':('2025-01-01','2025-06-30')}
COIN=['Financials','Crypto']
def rulefills(X,D=40,cut=-5):
    f=pd.concat([x.fills(D,False,mn=True,look=24) for x in X],ignore_index=True); f=f[~f['cat'].astype(str).isin(COIN)]
    for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
    f=early(f); f=f[(f.Y==0)&(~f.dated|(f.tocut>=cut))].copy(); f['rule']=np.where(f.dated,'N','U'); return f
def waiting(X,D=40,cut=-5):
    """cents waiting per hour for one contract an order, by rule"""
    W={}
    for x in X:
        A=x.A; ct,dated=cutoff(x.C.ticker.values); bad=x.C['cat'].isin(COIN).values; stop=A['ts'].max()
        p=np.array(panel(A['py'],A['ts'],A['side'],A['st'],x.sb,x.sst,A['close'],ct,24*HR,stop)); i=p[:,0].astype(int); F=100-np.maximum(p[:,2],p[:,3]); b=np.floor(F-D+1e-6); k=(b>=1)&~bad[i]
        for nm,d in(('N',dated[i]),('U',~dated[i])):
            s=pd.Series(b[k&d]).groupby(p[k&d,1].astype('int64')).agg(['sum','size']); s=s if nm not in W else W[nm].add(s,fill_value=0); W[nm]=s
        h0=(A['ts'][A['st'][:-1]]//HR+1); h1=A['close']//HR; g=~bad&(h1>h0); lo=h0[g].min(); z=np.zeros(h1[g].max()-lo+2); np.add.at(z,h0[g]-lo,4.); np.add.at(z,h1[g]-lo,-4.); s=pd.DataFrame(dict(sum=np.cumsum(z),size=np.cumsum(z)/2),index=(np.arange(len(z))+lo)*HR); s=s[s.index<=stop]; W['R3']=s if 'R3' not in W else W['R3'].add(s,fill_value=0)
    return W
def r3fills(which):
    f=frozenR3(cached(which)); z=pd.DataFrame(dict(t=f.ts.dt.as_unit('us').astype('int64').values,close=f.close.dt.as_unit('us').astype('int64').values,event=f.event.astype(str).values,ticker=f.ticker.values,cat=f['cat'].astype(str).values,bid=2.,won=(~f.win).astype(float).values,size=f['size'].values,beyond=1.,last=np.nan)); z['fee']=mfee(z.bid,f.ts); z['g']=100*z.won-2-z.fee; z['gs']=100*z.won-3-1.75*.02*.98; z['rule']='R3'; return z
def prep(f):
    z=f[['t','event','ticker','cat','bid','won','size','beyond','last','fee','g','gs','rule']].copy(); z['close']=f['close'] if 'close' in f else np.nan; z['event']=z.event.astype(str); return z
def simulate(F,W,A0,cap,ev=.01,rules=('N','U','R3'),half=False,cancel=False,stress=False,fixed=False):
    """returns daily profit, info. cancel: fills printed more than 50 cents from the last price are void"""
    F=F[F.rule.isin(rules)]; 
    if cancel: F=F[~(F['last']-F.beyond>50)]
    F=F.sort_values('t'); eq=A0;tied=0.;Q=[];pl={};E={};R={};n=0;hs=[];ws=[];per={}
    Ws=sum(W[r]['sum'].reindex(sorted(set().union(*[W[q].index for q in rules])),fill_value=0) for r in rules)/100; wh=Ws.index.values; wv=Ws.values
    adj=(F.gs if stress else F.g).values/100
    if half:                                  # half of each rule's own mean edge (weighted by size up to 100) taken off every fill
        w=np.minimum(F['size'].values,100); 
        for r in set(F.rule): k=(F.rule==r).values; adj=np.where(k,adj-.5*(F.g.values[k]*w[k]).sum()/w[k].sum()/100,adj)
    mx=0;tt=[];ut=[]
    for t,c,e,b,sz,g,r in zip(F.t.values,F.close.values,F.event.values,F.bid.values/100,F['size'].values,adj,F.rule.values):
        while Q and Q[0][0]<=t:
            u,_,a,p=heapq.heappop(Q); tied-=a; eq+=0 if fixed else p; d=int(u//(24*HR)); pl[d]=pl.get(d,0)+p
        if R.setdefault(e,r)!=r: continue
        k=np.searchsorted(wh,t,side='right')-1; w=wv[max(k,0)]; q=min(cap,max(0,eq-tied)/w if w>0 else cap); room=ev*eq-E.get(e,0); x=int(min(sz,q,room/b))
        if x<1: continue
        a=x*b; E[e]=E.get(e,0)+a; tied+=a; n+=1; tt.append(tied); ut.append(min(q,cap)*w); per[e]=per.get(e,0)+x*g; heapq.heappush(Q,(c,n,a,x*g))
    while Q: u,_,a,p=heapq.heappop(Q); eq+=p; d=int(u//(24*HR)); pl[d]=pl.get(d,0)+p
    s=pd.Series(pl,dtype=float).sort_index(); s.index=pd.to_datetime(s.index,unit='D'); return s,dict(fills=n,events=len(per),worst_event=min(per.values()) if per else 0,tied=np.mean(tt),tied_max=np.max(tt),waiting=np.mean(ut),waiting_max=np.max(ut))
def closes(F,X):
    m={}
    for x in X: m.update(zip(x.C.ticker,x.A['close']))
    k=F.close.isna(); F.loc[k,'close']=F.ticker.astype(str)[k].map(m); F['close']=F.close.astype('int64'); return F
def table_book(F,W,periods,out):
    R=[]
    for A0,cap in((10000,100),(50000,200),(250000,300)):
        for nm,k in {'N':dict(rules=('N',)),'R3 alone':dict(rules=('R3',)),'N+U':dict(rules=('N','U')),'N+U+R3':{},'N, half edge':dict(rules=('N',),half=True),'N, 50+ cancelled':dict(rules=('N',),cancel=True),'N, stress':dict(rules=('N',),stress=True),'N+U+R3, half edge':dict(half=True),'N+U+R3, 50+ cancelled':dict(cancel=True),'N+U+R3, stress':dict(stress=True)}.items():
            for p,(a,b,yrs) in periods.items():
                lo=pd.Timestamp(a).value//1000; hi=(pd.Timestamp(b)+pd.Timedelta('1D')).value//1000; z=F[(F.t>=lo)&(F.t<hi)]
                if not len(z): continue
                s,i=simulate(z,W,A0,cap,**k); e=A0+s.cumsum(); dd=(e/np.maximum.accumulate(np.r_[A0,e.values])[1:]-1).min()*100; m=s.groupby(s.index.to_period('M')).sum()
                R.append(dict(account=A0,cap=cap,book=nm,period=p,profit=s.sum(),usd_year=s.sum()/yrs,pct_year=100*s.sum()/yrs/A0,worst_fall=dd,months=len(m),bad_months=int((m<0).sum()),worst_month=m.min(),**i))
                if out is not None: out[(A0,nm,p)]=s
    return pd.DataFrame(R)
if __name__=='__main__':
    X=[Data('design'),Data('late')]; F=closes(pd.concat([prep(rulefills(X)),prep(r3fills('design')),prep(r3fills('late'))],ignore_index=True),X); W=waiting(X)
    for k,v in W.items(): v=v[v.index>=pd.Timestamp('2024-07-01').value//1000]; print(k,'waiting cents per 1 contract an order, later year: mean',round(v['sum'].mean()),'max',v['sum'].max(),'orders',round(v['size'].mean()))
    F.to_parquet(S+'book_fills.parquet'); pd.to_pickle(W,S+'wait.pkl'); out={}
    P={'A':('2021-07-01','2024-06-30',2.97),'B':('2024-07-01','2024-12-31',184/365),'C':('2025-01-01','2025-06-30',97/365)}
    R=table_book(F,W,P,out); R.to_csv(H+'/out/book_seen.csv',index=False,float_format='%.2f'); pd.set_option('display.width',260); print(R.round(1).to_string(index=False)); pd.to_pickle(out,S+'book_out.pkl')
