"""side reading: Track B's two leads as specialists beside MINT, D-Prod with MINT as fixed benchmark. The leads were found on these very years: flattered."""
from des import *
P,K,S,C,M,F=pickle.load(open('/tmp/arch2.pkl','rb')); B='/home/user/mint/research/barrier/payers/'
g=lambda f:pd.read_csv(B+f,index_col=0,parse_dates=True).iloc[:,0]
b=M['btc'].xE*M['btc'].k; go=(M['gold'].xE*M['gold'].k).reindex(b.index).fillna(0); e=.5*b+.5*go; a=g('m1s_daily.csv').reindex(b.index).fillna(0); c=g('m2b_daily.csv').reindex(b.index).fillna(0)
for st in('2017','2021-02-05'):
    X=np.c_[e,e+.10*a,e+.20*c,e+.10*a+.20*c][b.index>=st]; W=dprod(X,8.,.7,10**9,0); r=(W*X).sum(1); ix=b.index[b.index>=st]
    for nm,y in(('shared by D-Prod',r),('both always',X[:,3])):
        y=y*X[:,0].std()/y.std(); q=ix.year*2+(ix.month>6); s=200*pd.Series(y-X[:,0],ix).groupby(q).sum(); print(st,nm,'gain %+.2f (%.2f) points, last weight on MINT alone %.2f, lowest %.4f'%(s.mean(),s.std()/len(s)**.5,W[-1,0],np.exp(np.cumsum(y-X[:,0]).min())))
