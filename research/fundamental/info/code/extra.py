import sys,io,contextlib
src=open('/home/user/mint/research/fundamental/info/code/cal.py').read()
i=src.index("O['C1_neighbours']"); j=src.index("A['ds']="); k=src.index("# C3 Fed weeks")
import json
with contextlib.redirect_stdout(io.StringIO()): exec(src[:i])
X={}
def cst(c,m): L=[book(pos(r.index,loc(r.index,dates(t))),r,c) for t,r in m]; return show(*comb(L),*W1)
al=(('10-Year',IEF),('30-Year',TLT))
for c in(.0001,.0002,.0004,.0005): X[f'X1_cost_{c*100:.2f}%']=cst(c,al)
g,n,_=B; g=g[W1[0]:W1[1]];n=n[W1[0]:W1[1]]; X['X1_breakeven_cost_pct']=100*.0005*g.mean()/(g-n).mean()
bt=b.rets().btc; bx=(1+bt).groupby(IEF.index[np.minimum(IEF.index.searchsorted(bt.index),len(IEF)-1)]).prod()-1
gg=np.random.default_rng(5)
def bb(sh=False,**kw):
    L=[]
    for t in('10-Year','30-Year'):
        a=loc(bx.index,dates(t)); a=a+gg.integers(-10,11) if sh else a; L.append(book(pos(bx.index,a,**kw),bx,.001))
    return comb(L)
W=('2015-01-01','2025-06-30'); T=bb(); q=lambda x:x[W[0]:W[1]].mean()/x[W[0]:W[1]].std()*252**.5
N=[]
for _ in range(1000):
    L=[]
    for t in('10-Year','30-Year'): a=loc(bx.index,dates(t)); L.append(book(pos(bx.index,a+gg.integers(-10,11,len(a))),bx,.001)[1])
    N.append(q(sum(L)/2))
X['X2_btc']=dict(full=show(*T,*W),first=show(*T,'2015-01-01','2019-12-31'),second=show(*T,'2020-01-01','2025-06-30'),before=show(*bb(post=0),*W),after=show(*bb(pre=0),*W),late=show(*bb(late=1),*W),false_mean=float(np.mean(N)),false_sd=float(np.std(N)),share_beaten=float((np.array(N)<q(T[1])).mean()))
m,ac=money(*T,bb(late=1)[1]); X['X2_btc']['money']={a:m[a] for a in('eq_pp','se','lo','hi','x2cost_pp','late_pp','link_with_mint','by_year','without_best_year_pp')}
exec(src[j:k]); X['X3']={'first_half':b.link(E.z[:385],E.r5[:385],L=12),'second_half':b.link(E.z[385:],E.r5[385:],L=12)}|{t:b.link(g.z,g.r5,L=12) for t,g in E.groupby('t')}
X['X3_needed_link']={'IEF':res.needed_link(.0005,IEF['2009':].std(),5),'TLT':res.needed_link(.0005,TLT['2009':].std(),5)}
json.dump(b.clean(X),open('/home/user/mint/research/fundamental/info/results_extra.json','w'),indent=1)
for a,v in b.clean(X).items(): print(a,v)
