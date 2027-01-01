from my import *
ev=pd.read_csv('/home/user/mint/research/six/c2/gold/events.csv'); ev['t']=pd.to_datetime(ev.t); T=ev[ev.t>='2009-03-20']
for s in ['xauusd','xagusd','eurusd','usdjpy','spxusd','bcousd']:
    d=ny(s); r=np.log(d.h/d.l)*1e4; out=[]
    for m,x in T.groupby(T.t.dt.to_period('M')):
        v=[]
        for t in x[x.k!='fed'].t:
            w=[r.get(t+pd.Timedelta(minutes=k*60+j),np.nan) for k in(-1,0,1) for j in (0,1)]; w=np.array(w).reshape(3,2); w=np.where(np.isnan(w),0,w).max(1); v.append(w)
        v=np.mean(v,0); 
        if v.max()>0 and v.argmax()!=1: out.append((str(m),int(v.argmax()-1),v.round(0).tolist()))
    print(s,'months where news minute is not at 08:30:',out)
d=ny('xauusd'); i=d.index
H=pd.crosstab(i.to_period('M')[i>='2021-10'],i.hour[i>='2021-10']); H=H.loc[:, [8,12,13,14,15,16,17,18]]; print((H/21).round(0).astype(int).to_string())
