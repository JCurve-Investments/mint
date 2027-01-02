import sys;sys.path.insert(0,'/home/user/mint/research/solve/who2')
from lib import *
pb=np.log(cm('btc').PriceUSD); rb=pb.diff(); g=np.random.default_rng(0)
def xr(cols,f='xrp_main'):
    z=np.load(f'/tmp/who2/{f}.npz');R=pd.DataFrame(z['R'],index=pd.to_datetime(z['D']));return clue(R[cols].sum(axis=1))
def et(cols):
    z=np.load('/tmp/who2/eth_main.npz');R=pd.DataFrame(z['R'],index=pd.to_datetime(z['D']));s=np.log(R[cols].sum(axis=1).rolling(4).sum()+1)
    c=((s-s.rolling(52,min_periods=40).mean())/s.rolling(52,min_periods=40).std()).clip(-3,3);c.index=c.index+pd.Timedelta(days=1);return c.reindex(pd.date_range(c.index[0],'2025-06-30')).ffill(limit=6)
def two(X,net=False,act=False,a='2016',b='2025-06-30',lab=''):
    Z=[]
    for c,st in(('xrp','2016-01-01'),('eth','2016-07-01')):
        d=cm(c);p=d.PriceUSD;l=np.log(p);y=fwd(p)
        if net:
            r=l.diff();be=(r.rolling(90).cov(rb)/rb.rolling(90).var()).reindex(l.index);e=(l.shift(-5)-l)-be*(pb.shift(-5)-pb).reindex(l.index);y=e/(r.rolling(60).std()*np.sqrt(5))
        C=world(p)
        if act: C=C.assign(a=clue(d.AdrActCnt),t=clue(d.TxCnt))
        v,e,n,ex,ey,ix=link(X[c],y,C,max(a,st),b,full=True);Z.append((v,e,n,pd.Series(ex,ix),pd.Series(ey,ix)))
    ix=pd.date_range(min(z[3].index[0] for z in Z),max(z[3].index[-1] for z in Z));n=len(ix);EX=np.array([z[3].reindex(ix).fillna(0).values for z in Z]);EY=np.array([z[4].reindex(ix).fillna(0).values for z in Z]);k=np.sqrt((EX**2).sum(1)*(EY**2).sum(1))
    P=((EX*EY).sum(1)/k).mean();S=[((np.roll(EX,s,1)*EY).sum(1)/k).mean() for s in g.integers(60,n-60,400)]
    B=np.arange(n)//60;nb=B.max()+1;f=lambda q:np.array([np.bincount(B,w) for w in q]);A,XX,YY=f(EX*EY),f(EX**2),f(EY**2);Q=g.integers(0,nb,(1000,nb));bs=(A[:,Q].sum(2)/np.sqrt(XX[:,Q].sum(2)*YY[:,Q].sum(2))).mean(0)
    print(f'{lab:44s} MEAN {P:+.3f} ({max(np.std(S),bs.std()):.3f})  XRP {s(Z[0])}  ETH {s(Z[1])}')
def main():
    sm=[0,1,2];X={'xrp':xr(sm),'eth':et(sm)}
    two(X,lab='MAIN own next five days');two(X,net=True,lab='SECOND VIEW net of Bitcoin')
    print('-- shown');two(X,act=True,lab='after active addresses and payments');two(X,net=True,act=True,lab='net of Bitcoin, after activity')
    two(X,a='2016',b='2020',lab='to 2020');two(X,a='2021',lab='2021 on')
    two({'xrp':xr([0]),'eth':et([0])},lab='lots 1 to 2 floors');two({'xrp':xr([3,4,5]),'eth':et([3,4,5])},lab='middle lots');two({'xrp':xr(list(range(8))),'eth':et(list(range(8)))},lab='all lots');two({'xrp':xr([18]),'eth':X['eth']},lab='XRP: not from another hub')
if __name__=='__main__': main()
