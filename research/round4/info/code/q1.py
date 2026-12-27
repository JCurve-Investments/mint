"""Question 1: share of forced selling in a fall. usage: q1.py"""
from ev import *
rs=np.random.default_rng(1);O={}
def liqs(ss):
    F=[]
    for s in ss:
        d=pd.read_parquet(D+f'kr/{s}.parquet');d['t']=d.index//3600;d['s']=s;F.append(d)
    x=pd.concat(F).rename(columns={'liquidation-volume':'lq','trade-volume':'tv'});assert x.t.max()<END;x['share']=(x.lq/x.tv.where(x.tv>0));return x[['t','s','lq','tv','share']]
def slope(e,clue,y,base=True,tag=None):
    clue=clue.reindex(e.index);q=e[np.isfinite(clue)&np.isfinite(e[y])];c=rk(clue[q.index]);X=np.c_[c,basex(q)] if base else c[:,None];b,s,t,n,g=cl(X,q[y].values.astype(float),q.day.values);r=dict(slope=b[0],err=s[0],t=t[0],n=n,days=g)
    if tag: O[tag]=r;print(tag,{k:round(v,3) for k,v in r.items()})
    return r
def money(e,clue,tag,cost=.003):
    """buy after an event whose clue is in the top third of all earlier events, one equal bet each; net per trade in %"""
    q=e.assign(c=clue).dropna(subset=['c','R']).sort_values('t');lim=q.c.expanding(200).quantile(2/3).shift(1);on=(q.c>lim)&lim.notna();net=(np.expm1(q.R)-cost)*100;q=q.assign(net=net,on=on)[lim.notna()]
    b,s,t,n,g=cl(q.on.values[:,None].astype(float),q.net.values,q.day.values);b1,s1,t1,n1,g1=cl(np.zeros((q.on.sum(),0)),q.net[q.on].values,q.day[q.on].values);b0,s0,_,n0,_=cl(np.zeros((len(q),0)),q.net.values,q.day.values)
    O[tag]=dict(top_net=b1[0],top_err=s1[0],trades=n1,days=g1,all_net=b0[0],all_err=s0[0],top_less_rest=b[0],less_err=s[0]);print(tag,{k:round(v,3) for k,v in O[tag].items()})
if __name__=='__main__':
    K=sorted(s for s in UNI['kraken'] if os.path.exists(D+f'kr/{s}.parquet'));LQ=liqs(K);store={}
    for nm,dl,h in(('main',1,24),('no delay',0,24),('delay 3h',3,24),('4 hours',1,4),('72 hours',1,72)):
        e=events(K,dl,h).merge(LQ,on=['t','s'],how='left');new=~e.s.map(base).isin(OLD);n=e[new].reset_index(drop=True);store[nm]=(n,e[~new].reset_index(drop=True))
        slope(n,n.share,'y',tag=nm)
        if nm=='main':
            O['events']=dict(all=len(n),with_kraken_trades=int(n.share.notna().sum()),with_liquidation=int((n.share>0).sum()),median_share_if_any=float(n.share[n.share>0].median()));print(O['events'])
            slope(n,n.share,'y',False,'main, no baseline');slope(n,n.share,'yraw',tag='main, raw return');slope(n,n.share,'big',tag='main, chance of big loss');slope(n[n.share>0],n.share,'y',tag='only events with liquidations');n['any']=(n.share>0).astype(float).where(n.share.notna());slope(n,n['any'],'y',tag='any against none')
            slope(n,np.log1p(n.lq*0+n.share*np.exp(n.vr)),'y',tag='share times volume jump')
            for y0,y1 in((2022,2022),(2023,2023),(2024,2025)):
                yy=pd.to_datetime(n.t*3600,unit='s').dt.year;slope(n[(yy>=y0)&(yy<=y1)],n.share,'y',tag=f'main {y0}-{y1}')
            o=store[nm][1];slope(o,o.share,'y',tag='12 old coins');money(n,n.share,'money');money(o,o.share,'money, old coins')
            # shuffled clue and planted effect through the same line
            z=[slope(n,pd.Series(rs.permutation(n.share.values),n.index),'y')['t'] for _ in range(100)];pl=n.copy();pl['y']=n.y+.11*pd.Series(rk(n.share.values),n.index);O['checks']=dict(shuffled_sd_t=float(np.std(z)),planted=slope(pl,pl.share,'y')['slope']-O['main']['slope'])
            # mechanism: does forced selling mark falls that go too far? liquidations around the event
            m=n[n.share.notna()];b,s,t,k,_=cl(np.c_[rk(m.vr),rk(m.sd),rk(m.sell)],rk(m.share),m.day.values);O['what goes with the share']=dict(volume=b[0],swing=b[1],taker_sales=b[2]);b,s,t,k,_=cl(basex(m)[:,1:],rk(m.share),m.day.values);b2,s2,t2,_,_=cl(np.c_[rk(m.share),basex(m)[:,1:]],m.z.values.clip(0,10),m.day.values);O['fall in swings, more forced against less']=dict(slope=b2[0],err=s2[0])
    # second source: Binance coin-margined liquidations
    L=pd.read_parquet('/tmp/e8/raw/income/liq.parquet');L=L[L.side=='SELL'].groupby(['s','h']).n.sum().reset_index();S=[s+'USDT' for s in L.s.unique()];S=[s for s in S if os.path.exists(D+f'k1h/{s}.parquet')]
    for nm,dl in(('coin-margined source',1),('coin-margined source, no delay',0)):
        e=events(S,dl,24);e=e[(e.t>=L.h.min())&(e.t<L.h.max()-24)].copy();e['b']=e.s.str[:-4];e=e.merge(L,left_on=['b','t'],right_on=['s','h'],how='left',suffixes=('','_l')).reset_index(drop=True);e['share']=e.n.fillna(0)*10/np.exp(e.vr+e.lvol);slope(e,e.share,'y',tag=nm)
        if dl: money(e,e.share,nm+' money')
    O['p']=sf(O['main']['t']);save('q1.json',O);print({k:O[k] for k in('checks','what goes with the share','fall in swings, more forced against less','p')})
