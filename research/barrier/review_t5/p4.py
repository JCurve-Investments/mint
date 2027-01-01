from core import *
p=price(); W=zlog(obm('spent_value_ge365d_btc'),obm('supply_btc'))
B=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); G=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True)
def mk(w):
    b=B.loc[w[0]:w[1]]; g=(1+G.e1).cumprod().reindex(b.index.union(G.index)).ffill().reindex(b.index).pct_change().fillna(0); return b,g
def fit(x,tb,target,which):
    ex=x-tb; 
    if which=='swing': return ex*target/ex.std()+tb
    lo,hi=.1,4
    for _ in range(40):
        k=(lo+hi)/2; lo,hi=(k,hi) if mdd(ex*k+tb)<target else (lo,k)
    return ex*k+tb
ann=lambda x:((1+x).prod()**(365/len(x))-1)*100
for w in(('2015-10-02','2018-12-31'),('2019-01-01','2025-06-30'),('2015-10-02','2025-06-30')):
    b,g=mk(w)
    for nm,m in(('Bitcoin half',b.e1),('MINT',.5*b.e1+.5*g)):
        tb=b.tb; ms=(m-tb).std()
        for c in(5e-4,1e-3):
            k=book(W,p,c).net.reindex(m.index); k=k/k.std()*ms*.25
            x=m+k; eq=fit(x,tb,ms,'swing'); ef=fit(x,tb,mdd(m),'fall'); d=(eq-m).values*36500; rng=np.random.default_rng(4)
            def one(i):
                mm,kk,tt=m.values[i],k.values[i],tb.values[i]; u=mm-tt; z=u+kk; return (z*u.std()/z.std()-u).mean()*36500
            se=np.std([one(blocks(len(m),60,rng)) for _ in range(1500)])
            bad=m.nsmallest(int(len(m)*.05)).index; dd=(1+m).cumprod(); dd=dd/dd.cummax()-1
            print(f'{w[0][:7]}..{w[1][:7]} {nm:12s} {c*1e4:.0f}bp: base {ann(m):.1f}%/yr fall {mdd(m)*100:.1f} Sharpe {sh(m-tb):.2f}->{sh(x-tb):.2f}; equal swing {d.mean():+.2f} ({se:.2f}) pts, fall {mdd(eq)*100:.1f}; equal fall {ann(ef):.1f}%/yr ({ann(ef)-ann(m):+.1f}); link {np.corrcoef(m,k)[0,1]:+.2f}; on base worst 5% days book {k[bad].mean()/k.std():+.2f} swings, same sign loss {(k[bad]<0).mean():.2f}; base falls>10%: book {k[dd<-.1].mean()*36500:+.1f} pts/yr pace')
