# rough sizing of oracles missing in Round I: how good must a "leave now" reader be? (used data to June 2025, descriptive)
import sys;sys.path.insert(0,'/home/user/w/dd/research/dd')
from dd import *
M=real(.03);c=rf(M);mt=mint(M);W0=M.books.copy();px=M.p6
def tr(w):
  on=np.r_[0,w>0,0].astype(int);return np.flatnonzero(np.diff(on)==1),np.minimum(np.flatnonzero(np.diff(on)==-1),len(px)-1)
T=[tr(W0[h]) for h in range(4)]
def acc(W,wg=None): x=account(M,dict(wb=W.mean(0),wg=mt['wg'] if wg is None else wg))['2020':];z=c.reindex(x.index);m=metrics(x,z);return round(m['cagr'],1),round(m['maxdd'],1),round(m['sharpe_over_cash'],2)
print('MINT',acc(W0))
rng=np.random.default_rng(4)
# each day a reader says "the next 10 days fall": right with probability a; out for as long as he says so
f10=np.r_[px[40:]/px[:-40]-1,np.zeros(40)][:4*M.n];day=np.arange(4*M.n)//40
bad=np.array([ (px[min((k+1)*40,len(px)-1)]/px[k*40]-1)<0 for k in range(day.max()+1)])
for a in(.5,.55,.6,.65,.7,.8,1.):
  R=[]
  for _ in range(40 if a<1 else 1):
    ok=rng.random(len(bad))<a;say=np.where(ok,bad,~bad);R.append(acc(W0*(~say[day])[None]))
  print('10-day fall reader',a,np.median(R,0).round(2).tolist())
# gold oracle: skip gold in falling months
g=mt['wg'];p=M.pg;mo=pd.Series(M.days.to_period('M'));q=pd.Series(p[:len(mo)]).groupby(mo.values).first();up=(q.shift(-1).fillna(p[-1])>q).reindex(mo.values).values
print('gold, skip falling months',acc(W0,g*up));print('gold always held at its average',acc(W0,np.full(len(g),g[g>0].mean())));print('no gold',acc(W0,g*0))
