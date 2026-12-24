"""Account results of gated rules, design years; hedge none / btc; caps 5 and 10%"""
import sys;from port import *;from an import net
a,b=(sys.argv+['2020-02','2022-12'])[1:3] if len(sys.argv)>2 else('2020-02','2022-12')
X=pd.concat([pd.read_parquet(RUN+f'g/{m}.parquet') for m in sorted(U) if a<=m<=b and os.path.exists(RUN+f'g/{m}.parquet')])
S0,E0=pd.Timestamp(a+'-01'),pd.Period(b).end_time.floor('D');R=[]
for (v,s,ex),g in X.groupby(['v','s','ex']):
    for hd in(None,'btc'):
        for cap in(.05,.10):
            for mu in(1,2):
                k,sr=book(g,net(g,hd,mu),cap=cap,start=S0,end=E0);q=stat(sr,k);y=sr.groupby(sr.index.year).sum()*100
                R.append(dict(v=v,s=int(s),ex=ex,h=hd or '-',cap=cap,cost=mu,**q,**{f'y{c}':y[c] for c in y.index}))
R=pd.DataFrame(R);R.to_csv(OUT+f'gated_{a}_{b}.csv',index=False,float_format='%.3f')
pd.set_option('display.width',250);pd.set_option('display.max_rows',900)
q=R[(R.cap==.10)&(R.cost==1)&(R.s==1)].drop(columns=['cap','cost','s']);print(q[q.ex.isin(['h1','h4','h24','half4h'])].round(2).to_string(index=False))
q=R[(R.cap==.10)&(R.cost==1)&(R.s==-1)].drop(columns=['cap','cost','s']);print(q.sort_values('t_day').tail(12).round(2).to_string(index=False))
