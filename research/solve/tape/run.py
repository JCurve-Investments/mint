"""The one look. usage: run.py SYMBOL real|fake  (fake = returns mixed up in 60-day blocks plus a planted link, to test the program before the seal)"""
import sys; sys.path[:0]=['/home/user/mint/research/solve/tape','/home/user/mint/research/solve/who2']
from tab import *; import lib; from lib import cm,world,fwd,link,s
S,mode=sys.argv[1:3]; coin={'BTCUSDT':'btc','ETHUSDT':'eth'}[S]; a=hours(S); H,q=classes(a); D=daily(H,q); H2,q2=classes(a,False); D2=daily(H2,q2); H3,q3=classes(a,True,.995,.75); D3=daily(H3,q3)
p=cm(coin).PriceUSD; W=world(p); c=clue(D); x=c.shift(1)
if mode=='fake':
    g=np.random.default_rng(1); r=np.log(p).diff().dropna(); n=len(r); v=np.concatenate([r.values[i:i+60] for i in g.permutation(np.arange(0,n-60,60))]); r=pd.Series(0.,r.index); r.iloc[-len(v):]=v; r+=.15*r.rolling(60).std().fillna(0)*x.shift(1).reindex(r.index).fillna(0); p=np.exp(r.cumsum())*100; W=world(p)
y=fwd(p); Z='2018'; E='2025-06-30'
def P(n,x,y=y,C=W,a=Z,b=E): t=link(x,y,C,a,b); print(f'{n:38s}',s(t)); return t
print('== MAIN'); t=P('clue, next 5 days, all',x); P('early to 2021',x,b='2021'); P('late from 2022',x,a='2022'); print('two-sided p %.4f'%__import__('scipy.stats',fromlist=['x']).norm.sf(abs(t[0]/t[1])/1).__mul__(2),' 95%% one-sided upper bound %.3f'%(t[0]+1.645*t[1]))
print('== SHOWN: links'); z1=lambda D,n,k='v',w=7:zz(I(D,n,k,w)).reindex(D.index).clip(-3,3).shift(1)
for n,l in(('L','large alone'),('S','small alone'),('M','middle alone'),('A','all orders')): P(l,z1(D,n)); P('   early',z1(D,n),b='2021'); P('   late',z1(D,n),a='2022')
P('by number of orders',clue(D,'n').shift(1)); P('largest .5% less small',clue(D3).shift(1)); P('largest .5% alone',z1(D3,'L')); P('no day of delay',c); P('sum of 1 day',clue(D,w=1).shift(1)); P('sum of 20 days',clue(D,w=20).shift(1))
for h in(1,20): P(f'next {h} days',x,fwd(p,h))
P('raw, nothing held equal',x,C=None); xa=clue(D2).shift(1); P('zero-fee days kept in',xa); P('zero-fee days alone',xa,a=ZF[0],b=ZF[1])
b=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True)[:E]; held=b.held.copy(); held.index=held.index-pd.Timedelta(days=1); P("with MINT's own holding held equal too",x,C=pd.concat([W,held.rename('held')],axis=1)); P('with the last day too',x,C=W.assign(m1=np.log(p).diff()))
print('by year',{k:round(link(x,y,W,str(k),str(k),nshift=50)[0],2) for k in range(2018,2026) if x.loc[str(k)].notna().sum()>150})
print('== CAUSE'); l=np.log(p); i7=[I(D,n) for n in 'LS']; m7=l-l.shift(7); d1=l.diff()
for n,i in zip(('large','small'),i7): print(n,'week flow with the SAME week price %.2f'%pd.concat([i,m7],axis=1).dropna().corr('spearman').iloc[0,1],'with own next week %.2f'%pd.concat([i,i.shift(-7)],axis=1).dropna().corr('spearman').iloc[0,1],'with the week before price %.2f'%pd.concat([i,m7.shift(7)],axis=1).dropna().corr('spearman').iloc[0,1])
print('fact with what price shows',pd.concat([x,W],axis=1).loc[Z:].dropna().corr('spearman').iloc[0,1:].round(2).to_dict())
if S=='BTCUSDT':
    hp=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',index_col=0,parse_dates=True)[:'2025-06-30 23:00']; hp=hp[~hp.index.duplicated()].asfreq('h'); lc=np.log(hp.close); rh=lc-np.log(hp.open)
    for n in 'LS':
        i=(H[f'{n}v_net']/H[f'{n}v_all']).reindex(hp.index); i=i if mode=='real' else i.shift(5000); o=f'{n} hourly flow: same hour %.3f'%pd.concat([i,rh],axis=1).dropna().corr('spearman').iloc[0,1]
        for h in(1,4,24):
            d=pd.concat([i,lc.shift(-h)-lc,rh],axis=1).dropna(); R=lib.rk(d.values); X=np.c_[np.ones(len(R)),R[:,2]]; e=lib.res(R[:,0],X); f=lib.res(R[:,1],X); B=(d.index-d.index[0]).days.values//30; nb=B.max()+1; xy=np.bincount(B,e*f,nb); k=np.sqrt((e@e)*(f@f)); G=np.random.default_rng(0).integers(0,nb,(1000,nb)); xx=np.bincount(B,e*e,nb); yy=np.bincount(B,f*f,nb); o+=f' | next {h} h {e@f/k:+.4f} ({(xy[G].sum(1)/np.sqrt(xx[G].sum(1)*yy[G].sum(1))).std():.4f})'
        print(o)
if S=='BTCUSDT':
    # row t of the base = start of day t = end of day t-1; the clue of day t-2 is used, as in the main test
    T=c.index[0]; u=(c if mode=='real' else c.shift(200)).shift(2).reindex(b.index); r1=b.close.pct_change().shift(-1).fillna(0); A=c.first_valid_index(); w=(b.index>=A); tb=b.tb
    pay=lambda h,k:h*(r1-tb)-k*h.diff().abs().fillna(0); print('== MONEY check of days %.3f'%(b.held*r1).corr(b.e1.shift(0)))
    for TL in(.15,.3):
        for k in(.0005,.001):
            B0=pay(b.held,k)[w]; g0=pay((b.held*(1+TL*u.fillna(0)).clip(0,2)).clip(0,1),k)[w]; dd=(g0*B0.std()/g0.std()-B0).values; bl=np.add.reduceat(dd,np.arange(0,len(dd),60)); G=np.random.default_rng(0).integers(0,len(bl),(2000,len(bl))); f=36500/len(dd); print(f'tilt {TL} cost {k*1e4:.0f} bp: {dd.sum()*f:+.2f} ({(bl[G].sum(1)*f).std():.2f}) points a year on the Bitcoin half')
    print('== BREAKOUTS'); on=(b.held>.05)&w; sp=((on!=on.shift(fill_value=False)).cumsum()).where(on); base=pay(b.held,.0005); st=sp.dropna().drop_duplicates().index; st=[t for t in st if u.get(t)==u.get(t) and t>A]; sp=sp.where(sp.isin(sp[st])); ids=sp[st].values; cu=u[st].values; gg=[np.flatnonzero((sp==i).values) for i in ids]; h=b.held.values
    sing=np.array([base.values[j].sum() for j in gg]); allj=np.concatenate(gg); bb=base.values[allj]
    def go(cl):
        m=(1+.5*cl).clip(0,2); hh=pd.Series(0.,b.index); 
        for j,k in zip(gg,m): hh.iloc[j]=np.minimum(h[j]*k,1)
        v=pay(hh,.0005).values; z=bb.std()/v[allj].std(); e=np.array([v[j].sum() for j in gg])*z; los=sing<0; top=np.argsort(-sing)[:10]; return 1-e[los].sum()/sing[los].sum(),e[top].sum()/sing[top].sum(),(e.sum()-sing.sum())*36500/w.sum()
    real=np.array(go(cu)); g=np.random.default_rng(0); R=np.array([go(g.permutation(cu)) for _ in range(1000)]); print('rises',len(gg),'false',int((sing<0).sum()),'| false-rise loss saved %.0f%%, random sizes %.0f%% (%.0f) | ten best kept %.0f%% | result %+.1f points a year, random %+.1f (%.1f)'%(100*real[0],100*R[:,0].mean(),100*R[:,0].std(),100*real[1],real[2],R[:,2].mean(),R[:,2].std()),'| link of clue and result %.2f'%pd.Series(cu).corr(pd.Series(sing),'spearman'),'(%.2f)'%(len(cu)-1)**-.5)
    hi=p>=p.rolling(20).max(); f=hi&~hi.shift(1,fill_value=False).rolling(10).max().astype(bool); d=pd.concat([x,fwd(p,20)],axis=1)[f].loc[A:].dropna(); print('fresh 20-day highs',len(d),'link with the next 20 days %.2f (%.2f)'%(d.corr('spearman').iloc[0,1],(len(d)-1)**-.5))
if mode=='real':
    pd.DataFrame(dict(clue=c,**{f'{n}_{k}':D[f'{n}v_{k}'] for n in 'LMS' for k in('net','all')},L_z=zz(I(D,'L')).reindex(D.index),S_z=zz(I(D,'S')).reindex(D.index),big_limit=q.big.where(q.ok),small_limit=q.small.where(q.ok))).loc[:E].round(5).to_csv(f'tape_daily_{S}.csv',index_label='day')
