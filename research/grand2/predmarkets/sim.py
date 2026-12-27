"""Rule T (taker favourite) and M (resting seller of long shots) from the tape. Returns one row a fill."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *
def ruleM(t):
    """order to sell a long shot rests one hour at the last price paid for it in the 24 hours before that hour"""
    x=t.sort_values(['ticker','yes','ts'],kind='stable'); k=x.groupby(['ticker','yes'],observed=True).ngroup().values
    tv=x.ts.dt.tz_localize(None).values; H=tv.astype('datetime64[h]').astype('int64'); c=x.c.values;n=x.n.values;N=len(x)
    new=np.r_[True,(k[1:]!=k[:-1])|(H[1:]!=H[:-1])]; st=np.flatnonzero(new); b=np.cumsum(new)-1
    q=np.full(len(st),np.nan); ok=(k[st[1:]]==k[st[1:]-1])&(H[st[1:]]-H[st[1:]-1]<=24); q[1:][ok]=c[st[1:]-1][ok]
    Q=q[b]; up=np.where(c>Q,n,0.); at=np.where(c>=Q,n,0.)
    r=x.iloc[st][['ticker','event','cat','series','ts','close','day','hrs','win']].copy(); r['ts']=pd.DatetimeIndex(H[st].astype('datetime64[h]').astype('datetime64[us]')).tz_localize('UTC')
    r['q']=q; r['strict']=.5*np.bincount(b,up,len(st)); r['touch']=.1*np.bincount(b,at,len(st)); r['yes']=x.yes.values[st]
    r['nx']=np.r_[np.where(k[st[1:]]==k[st[:-1]],c[st[1:]],np.nan),np.nan]
    r=r[(r.q>=1)&(r.touch>0)]; r['hrs']=(r.close-r.ts).dt.total_seconds()/3600
    r['g']=r.q-100*r.win; r['stake']=100-r.q; return r
def ruleT(t):
    """a taker bought a favourite; we buy at the next trade of the same side within an hour, first time each day"""
    x=t.sort_values(['ticker','yes','ts'],kind='stable'); k=x.groupby(['ticker','yes'],observed=True).ngroup().values
    ok=np.r_[(k[1:]==k[:-1])&((x.ts.values[1:]-x.ts.values[:-1])<=np.timedelta64(1,'h')),False]
    r=x[['ticker','event','cat','series','ts','close','day','hrs','win','yes','c']].copy(); r['c2']=np.r_[x.c.values[1:],np.nan]; r['size']=.25*np.r_[x.n.values[1:],0]
    r=r[ok&(r.c>=50)]; r['d']=r.ts.dt.floor('D'); r['g']=100*r.win-r.c2; r['stake']=r.c2; return r
def pick(r,b,lo,hi):  # taker: band and window, first signal a contract a day
    z=r[(r.c>=100-b)&(r.hrs>lo)&(r.hrs<=hi)&((r.c2-r.c).abs()<=3)]; return z.drop_duplicates(['ticker','yes','d'])
WIN={'all':(0,1e9),'<24h':(0,24),'>24h':(24,1e9)}
def stat(net,stake,day,ev):
    # amendment 2: profit of all bets over stake of all bets (one contract each), not the mean of single ratios, which a few 2-cent entries rule
    y=np.asarray(net/stake)*100; m,s,k=cl(y,np.asarray(stake),day); return dict(bets=len(y),days=k,events=pd.factorize(ev)[0].max()+1 if len(y) else 0,ret=m,se=s,low=m-s)
def grid(t,cats=None):
    A=ruleM(t);T=ruleT(t);R=[]
    cs=['ALL']+[c for c,n in t.groupby('cat',observed=True).event.nunique().items() if n>=300]
    for c in cs:
        a=A if c=='ALL' else A[A.cat==c]; u=T if c=='ALL' else T[T.cat==c]
        for b in(5,10,20,35):
            for w,(lo,hi) in WIN.items():
                z=a[(a.q<=b)&(a.hrs>lo)&(a.hrs<=hi)]; s=z[z.strict>0]
                for nm,v in(('M strict',s),('M touch',z)):
                    if len(v)>=100: R.append(dict(rule=nm,cat=c,band=b,win=w,**stat(v.g-mfee(v.q,v.ts),v.stake,v.day,v.event)))
                v=pick(u,b,lo,hi)
                if len(v)>=100: R.append(dict(rule='T',cat=c,band=b,win=w,**stat(v.g-tfee(v.c2),v.stake,v.day,v.event)))
    return pd.DataFrame(R),A,T
if __name__=='__main__':
    t=cached('design')
    if len(sys.argv)>1 and sys.argv[1]=='control':
        # one random number a contract, shared by all its bets; each bet wins with exactly its traded price (or 2 cents off) as the chance
        rng=np.random.default_rng(7); A=ruleM(t);A=A[A.q<=10];T=pick(ruleT(t),35,0,1e9); out=[]
        for lab,d in(('fair',0.),('planted: long shots win 2 cents less often',2.)):
            for r in range(20):
                u=pd.Series(rng.random(len(t.ticker.cat.categories)),index=t.ticker.cat.categories); ua=100*u.reindex(A.ticker.astype(str)).values; ut=100*u.reindex(T.ticker.astype(str)).values
                gm=A.q.values-100*(ua<A.q.values-np.minimum(d,A.q.values)); gt=100*(ut<T.c2.values+np.minimum(d,100-T.c2.values))-T.c2.values
                k=A.strict.values>0; m=stat(gm[k],A.stake.values[k],A.day.values[k],A.event[k]); n=stat(gt-tfee(T.c2.values),T.stake.values,T.day.values,T.event); q=stat(gt,T.stake.values,T.day.values,T.event)
                out.append((lab,m['ret'],m['ret']/m['se'],q['ret'],q['ret']/q['se'],n['ret']))
        o=pd.DataFrame(out,columns=['outcomes','M strict %','t','T gross %','t2','T after fee %']); g=o.groupby('outcomes'); r=pd.concat([g.mean(),g[['t','t2']].agg(lambda x:(x.abs()>1.96).mean()).add_prefix('share beyond 1.96: ')],axis=1).round(2); print(r.T.to_string()); r.to_csv(__file__.rsplit('/',1)[0]+'/out/control.csv')
    else:
        g,A,T=grid(t); g.to_csv(__file__.rsplit('/',1)[0]+'/out/grid_design.csv',index=False,float_format='%.3f'); pd.set_option('display.width',200,'display.max_rows',900); print(g.round(2).to_string(index=False))
