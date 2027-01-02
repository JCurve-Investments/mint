"""Second design: income from long insurance, hedged with shares. one leg: daily P&L per share value, delta removed"""
import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from pack import *
def leg(m,z,c,L,q,a,b,mult=1.,band=None):
    """like pack.real for one leg, plus the share position that removes its delta; returns o (income, net of half spread), dlt, ohs, cover"""
    S,r=under(m); ix=S.index; P=pd.read_pickle(f'/tmp/optfull/p_{m}.pkl'); lo,hi=(band or BAND|{182:(136,259),7:(4,11)})[L]; p=P.reset_index(); p=p[(p.date.dt.year>=a)&(p.date.dt.year<=b)&(p.n>=lo)&(p.n<=hi)]; p['g']=(p.n-L).abs(); p=p.sort_values(['date','g']).drop_duplicates('date'); ex=set(p.expiration); E=[];Q=[]
    for y in range(a,b+1):
        if not os.path.exists(f'/tmp/optfull/{m}.{y}.ok'): continue
        D=pd.read_parquet(f'/tmp/optfull/{m}.{y}.ok'); D=D[D.expiration.isin(ex)&(D.call==bool(c))].drop_duplicates(['date','expiration','strike']); g=D[(D.ask>D.bid)&(D.bid>0)].merge(p[['date','expiration','F','atm','T','df']],on=['date','expiration']); g['e']=(np.log(g.strike.astype(float)/g.F)/(g.atm*g['T']**.5)-z).abs(); g=g.sort_values(['date','e']).drop_duplicates('date'); E.append(g[g.e<.3]); Q.append(D[D.ask>0][['date','expiration','strike','bid','ask']])
    E=pd.concat(E); Q=pd.concat(Q).merge(E[['expiration','strike']].drop_duplicates(),on=['expiration','strike']); Q['mid']=(Q.bid.astype(float)+Q.ask)/2; W=Q.set_index(['date','expiration','strike']).mid.unstack([1,2]); days=ix[(ix.year>=a)&(ix.year<=b)]; W=W.reindex(days); sv=S.reindex(days).values; rf=bills(ix).reindex(days).values; o=np.zeros(len(days)); op=o.copy(); cov=o.copy(); dt=o.copy(); dn=days.values.astype('datetime64[D]').astype(int); ser={}
    Fm=(P.F/P.S).unstack(1).reindex(days).ffill(limit=10)
    for i,k in enumerate(W.columns):
        x=W.values[:,i]; e=np.searchsorted(days.values,np.datetime64(k[0]),side='right')-1; al=k[0]<=days[-1]; end=e if al else len(days)-1; f=np.flatnonzero(np.isfinite(x[:end+1]))
        if not len(f): continue
        st=f[0]; s_=sv[st:end+1]; K=float(k[1]); intr=np.maximum(s_-K,0) if c else np.maximum(K-s_,0); seg=(pd.Series(x[st:end+1]-intr).ffill()+intr).values.copy(); 
        if al: seg[-1]=intr[-1]
        T=np.maximum(np.datetime64(k[0]).astype('datetime64[D]').astype(int)-dn[st:end+1],.5)/365; F=s_*(Fm[k[0]].values[st:end+1] if k[0] in Fm else 1.); F=np.where(np.isfinite(F),F,s_); iv=ivol(seg,F,np.full(len(seg),K),T,np.full(len(seg),bool(c))); ser[k]=(st,seg,al,dl(F,K,iv,T,np.full(len(seg),bool(c))))
    pos={d:i for i,d in enumerate(days)}
    for d,e,K,bid,ask in E[['date','expiration','strike','bid','ask']].itertuples(index=False):
        i=pos[d]; st,seg,al,de=ser[(e,K)]; n=np.searchsorted(days.values,np.datetime64(e),side='right')-1-i if al else max(int(round((e-d).days*252/365)),1); v=seg[i-st:]; l=len(v)-1
        if n<1 or l<1: continue
        o[i+1:i+1+l]+=q/n*(np.diff(v)/sv[i:i+l]-v[:-1]/sv[i:i+l]*rf[i:i+l]/252); h=abs(q)*(mult*(ask-bid)/2+.0065)/sv[i]; o[i]-=h/n; op[i:i+l]+=h/n; cov[i:i+l]+=1/n; dt[i:i+l]+=q/n*de[i-st:][:l]
    gap=pd.Series(ix,ix).diff().dt.days.fillna(1); return pd.DataFrame(dict(o=o,ohs=op,cover=cov,dlt=dt,ex=(r-bills(ix)*gap/365).reindex(days),gap=gap.reindex(days)),days)
def combine(legs,tc=1e-4):
    o=sum(x.o for x in legs); d=sum(x.dlt for x in legs); ex=legs[0].ex; return o-d.shift(1).fillna(0)*ex-d.diff().abs().fillna(0)*tc, sum(x.ohs for x in legs)
def eng2(u,ohs,cap=4.):
    v=u.ewm(halflife=60).std()*252**.5; w=(.10/v).clip(upper=cap).fillna(0).copy(); w.iloc[:60]=0; h=pd.Series(hyst(w.values),u.index); return h.shift(1).fillna(0)*u-h.diff().abs().fillna(0)*ohs,h
def rep(lab,u,ohs,s,e,ex):
    from late_m import boot,fall
    x,h=eng2(u,ohs); x=x[s:e]; y=u[s:e]; er=boot(x.values,ex[s:e].values,B=126); q=lambda a,b:100*x[a:b].sum(); wk=x.groupby(pd.Grouper(freq='W')).sum(); ew=ex[s:e].groupby(pd.Grouper(freq='W')).sum(); print(f'{lab}: flat points {25200*y.mean():.2f} reward {SR(y):.2f} | sized reward {SR(x):.2f} ({er[1]:.2f}) swing {100*x.std()*252**.5:.1f} size {h[s:e].mean():.2f} fall {fall(x):.1f} worst day {100*x.min():.1f} link with shares by week {wk.corr(ew):.2f} | aut08 {q("2008-09-01","2008-11-30"):.1f} aug11 {q("2011-07-25","2011-10-03"):.1f} aug15 {q("2015-08-10","2015-09-30"):.1f} feb18 {q("2018-01-26","2018-02-28"):.1f} mar20 {q("2020-02-20","2020-03-23"):.1f} 2022 {q("2022-01-04","2022-10-12"):.1f}',flush=True); return x
if __name__=='__main__':
    for m in('spy','iwm','qqq'):
        s0='2009-01' if m!='qqq' else '2012-01'; A=leg(m,-1.,0,365,-1,2008,2016); cs={k:leg(m,-2.,0,L,1,2008,2016) for k,L in(('30',30),('91',91),('182',182))}
        u,oh=combine([A]); rep(f'{m} sold yearly put alone',u,oh,s0,'2016',A.ex)
        for k,B in cs.items(): u,oh=combine([A,B]); rep(f'{m} with put -2 of {k} days',u,oh,s0,'2016',A.ex)
