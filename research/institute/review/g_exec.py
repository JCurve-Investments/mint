import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/institute/exec_capital')
from lib import *; import zipfile
M=real(); c={}; I=targets(M,XR,'E1',c); base=ex(M,I); k1=ex(M,I,zs=.02,P=dict(zd=.02)); 
for a in WINS:
    on=won(a); j=judge(k1[0],base[0],M.ir,'K1',a); print('engine again',a,round(j['eq'],3),round(j['err'],3),round(j['raw'],3),round(j['ret'],2))
# own small ledger of the dollars at the exchange: all flows but transfers taken from the hourly places of E1, own transfer rule, own interest
H=base[3]; n=len(H); T,D,K_,cx,ck,q,G,E=[H[:,i] for i in range(8)]; irh=np.repeat(M.ir,24)[:n]/24; day=np.repeat(np.arange(len(RD)),24)[:n]
print('hours owed %',100*(D<0).mean(),'mean D',100*D.mean(),'D by hour jump at midnight',np.abs(np.diff(D)[23::24]).mean(),np.abs(np.diff(D)).mean())
P=M.p[:n]; Pn=M.p[1:n+1]; g=np.r_[E[1:]/E[:-1],1]; fl=np.r_[D[1:]*g[:-1]-D[:-1],0.]                      # change of dollars in units of this hour's account, transfers in
pnl=q*(Pn/P-1)-q*np.repeat(M.fund.reshape(len(RD),-1).mean(1),24)[:n]/8760; inte=np.where(D<0,D*(irh+.05/8760),0.); rest=fl-pnl-inte     # rest = fees and transfers
tr=np.where(np.abs(rest)>.03,rest,0.); print('transfers seen a year',(tr!=0).sum()/(n/8760)); flow=fl-inte-tr
def sim(lim,delay=24,both=True):
    d=0.; get=-1; w=0.; nt=0; gain=np.zeros(n)
    for t in range(n):
        if t==get:
            if abs(d)>lim: w=d; d=0.; nt+=1
            get=-1
        if t%24==0 and get<0 and abs(d)>lim: get=t+delay
        gain[t]=(d*(irh[t]+.05/8760) if d<0 else 0.)-d*irh[t]            # against the same dollars in T-bills
        d=(d+flow[t]+(d*(irh[t]+.05/8760) if d<0 else 0))/g[t]
    return gain,nt/(n/8760)
A={l:sim(l) for l in(.05,.02,.01)}
for a in WINS:
    on=won(a)[day]; print('own ledger: cost of dollars at the exchange, points a year',a,{l:round(876000*A[l][0][on].mean(),3) for l in A},'transfers',{l:round(A[l][1],1) for l in A})
# own reading of one-minute prices
o=pd.read_csv('/tmp/bn1m/orders.csv',parse_dates=['date']); o=o[(o.date>='2020-01-01')&(o.date<='2025-06-26')]; rng=np.random.default_rng(3); mon=rng.choice(pd.period_range('2020-01','2025-05',freq='M').astype(str),24,replace=False); R=[]
for m_ in mon:
    f=f'/tmp/bn1m/z/BTCUSDT-1m-{m_}.zip'
    with zipfile.ZipFile(f) as z: d=pd.read_csv(z.open(z.namelist()[0]),header=None)
    d=d[pd.to_numeric(d[0],errors='coerce').notna()].astype(float); t=d[0].where(d[0]<1e14,d[0]/1000); s=pd.Series(d[4].values,(t//60000).astype(int)); hl=pd.Series((d[2]/d[3]-1).values,s.index); u=o[o.date.dt.strftime('%Y-%m')==m_]
    for r in u.itertuples():
        k=int((pd.Timestamp(RD[0])+pd.Timedelta(hours=r.i)).value//60_000_000_000)-1
        if k in s.index and k+61 in s.index: R.append((m_,r.net,s[k]/r.P-1,s[k+1]/s[k]-1,s[k+5]/s[k]-1,s[k+60]/s[k]-1,r.d1,r.d5,r.d60,r.fee/abs(r.perp) if abs(r.perp)>1e-9 else np.nan,r.slip/abs(r.net),hl[k+1]))
R=pd.DataFrame(R,columns='m net p0 a1 a5 a60 d1 d5 d60 fee slip hl'.split()); y=len(mon)/12; print('orders checked',len(R),'max gap of my delay to theirs',(R.a5-R.d5).abs().max(),(R.a60-R.d60).abs().max(),'price at decision max gap bp',1e4*R.p0.abs().max(),'fee bp',1e4*R.fee.median(),'slip bp mean',1e4*(R.slip*R.net.abs()).sum()/R.net.abs().sum())
B=R.groupby('m'); print('delay cost points a year in the sampled months',{k:(round(100*(R.net*R[k]).sum()/y,3),round(100*B.apply(lambda x:(x.net*x[k]).sum(),include_groups=False).std()*len(mon)**.5/y,3)) for k in('a1','a5','a60')})
al=pd.read_csv('/tmp/bn1m/orders.csv',parse_dates=['date'])
for a in('2015-10-01','2020-01-01'):
    u=al[(al.date>=a)&(al.date<='2025-06-26')]; yy=(pd.Timestamp('2025-06-26')-pd.Timestamp(a)).days/365; print(a,'orders',len(u)/yy,'turnover',u.net.abs().sum()/yy,'fee',100*u.fee.sum()/yy,'slip',100*u.slip.sum()/yy,{f'{A:.0f}$ account, min {mn}':round(100*(u.net.abs()*A<mn).mean()) for A in(1e4,2.5e4,1e5) for mn in(5,10,50,100)}, 'share of traded money below 100$ at 10k',round(100*u.net.abs()[u.net.abs()<.01].sum()/u.net.abs().sum()), 'min .001 BTC today-like 60-100k at 10k: 60$',round(100*(u.net.abs()*1e4<60).mean()),'100$',round(100*(u.net.abs()*1e4<100).mean()))
