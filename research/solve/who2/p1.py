import sys;sys.path.insert(0,'/home/user/mint/research/solve/who2')
from lib import *
z=np.load('/tmp/who2/full.npz');R=pd.DataFrame(z['R'],index=pd.to_datetime(z['D']))
b=cm('btc');p=b.PriceUSD;small=R[[0,1,2]].sum(axis=1); x=clue(small);W=world(p);y=fwd(p)
if __name__=='__main__':
    print(R.groupby(R.index.year)[[48,50,51]].mean().round(0).T.to_string()); print('small/day',small.groupby(small.index.year).mean().round(0).to_dict())
    for a,c,n in[('2012','2025-06-30','all'),('2012','2018','early'),('2019','2025-06-30','late')]: print(n,'partial',s(link(x,y,W,a,c)),' raw',s(link(x,y,None,a,c)))
    L=pd.read_csv('/home/user/mint/research/solve/who/small_deliveries_daily.csv',index_col=0,parse_dates=True);print(L.head(2),L.tail(1))
    F=pd.read_csv('/home/user/mint/research/solve/who/flows_daily.csv',index_col=0,parse_dates=True);print(F.columns.tolist())
