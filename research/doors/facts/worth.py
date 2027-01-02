"""money: E1's gold position sized by the clue; gold half and whole MINT (half each). Engine ledger: bottle2/base.py, engines/spec.py"""
import sys,pickle; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from lib import *
C,T,_=pickle.load(open('/tmp/facts/prem.pkl','rb')); U,u5=pickle.load(open('/tmp/facts/pool.pkl','rb'))
B='/home/user/mint/research/bottle2/base_'; g=pd.read_csv(B+'gold.csv',index_col=0,parse_dates=True); b=pd.read_csv(B+'btc.csv',index_col=0,parse_dates=True)
ret=g.close.shift(-1)/g.close-1; pos=g.held.values; tb=g.tb.values
def book(w,cost): w=np.nan_to_num(w); tr=np.abs(np.diff(w,prepend=w[0])); return np.nan_to_num(ret.values)*w-w*tb-tr*cost   # above T-bills
bt=(1+b.e1).cumprod(); bt0=(1+b.tb).cumprod(); 
def btc(ix): a=bt.reindex(ix,method='ffill'); c=bt0.reindex(ix,method='ffill'); return ((a.shift(-1)/a-1)-(c.shift(-1)/c-1)).fillna(0).values
def stat(x,y): s=x.std(); return 25200*(y.mean()/y.std()-x.mean()/x.std())*s, 25200*x.mean(), 100*s*252**.5
def err(x,y,ix,n=1000):
    k=(ix.year*12+ix.month-1)//3; q=np.unique(k); J=[np.flatnonzero(k==z) for z in q]; R=np.random.default_rng(2); return np.std([stat(x[j],y[j])[0] for j in (np.concatenate([J[i] for i in R.integers(0,len(q),len(q))]) for _ in range(n))])
def run(n,u,a,e='2025-06-30'):
    z=u.reindex(g.index); z=z.clip(-1.5,1.5)
    def w(z,lag=1): return np.minimum(pos*(1+.5*np.nan_to_num(z.shift(lag).values)),1.)
    I=(g.index>=a)&(g.index<=e); ix=g.index[I]; X=btc(ix); o=[]
    for lag,c in((1,.0005),(1,.001),(2,.0005)):
        x=book(pos,c)[I]; y=book(w(z,lag),c)[I]; o.append('%+.2f (%.2f)'%(stat(x,y)[0],err(x,y,ix)))
    x=book(pos,.0005)[I]; y=book(w(z),.0005)[I]; k=(ix>='2015-10-01'); m0=(.5*x+.5*X)[k]; m1=(.5*y*(x.std()/y.std())+.5*X)[k]; R=np.random.default_rng(3); L=len(z); s=[stat(x,book(np.minimum(pos*(1+.5*np.nan_to_num(np.roll(z.values,int(R.integers(250,L-250))))),1.),.0005)[I])[0] for _ in range(200)]
    print(f'{n} {ix[0].date()}..{ix[-1].date()}: gold half {stat(x,x)[1]:.1f} a year over bills; gain at equal swing {o[0]}, double cost {o[1]}, a day later {o[2]} | whole MINT since Oct 2015 {stat(m0,m1)[0]:+.2f} ({err(m0,m1,ix[k]):.2f}) | shifted copies {np.mean(s):+.2f} ({np.std(s):.2f}), as good {np.mean(np.array(s)>=stat(x,y)[0]):.2f} | extra trading {np.abs(np.diff(w(z)[I])).sum()/I.sum()*252-np.abs(np.diff(pos[I])).sum()/I.sum()*252:.1f} units a year; halves',[round(stat(x[q],y[q])[0],2) for q in(slice(0,len(x)//2),slice(len(x)//2,None))],flush=True)
    d=pd.DataFrame(dict(base=x,sized=y,clue=z[I].shift(1)),ix); d.index.name='t'; return d
scale=lambda u:u/u.expanding(250).std()
d5=run('F5 pool',scale(u5),'2007-01-01'); d5.round(7).to_csv(ME+'f5_daily.csv')
cen=lambda u:(u-u.expanding(250).mean())/u.expanding(250).std()
if __name__=='__main__': run('F4 as sealed (fault)',scale(C['LOCAL']),'2011-01-01','2025-03-14')
d4=run('F4 local funds, centred',cen(C['LOCAL']),'2011-01-01','2025-03-14'); d4.round(7).to_csv(ME+'f4_daily.csv')
run('   Japan 1540 alone (picked after)',cen(C['loc 1540.T']),'2011-07-01','2025-03-14')
