from t2 import *
d=pd.read_parquet(O+'lst.parquet');d['ts']=pd.to_datetime(d.t,unit='ms');R={}
for s,a in(('BETHETH','2021-01-31'),('WBETHETH','2023-06-01'),('BNSOLSOL','2024-11-01')):
    x=d[d.s==s].set_index('ts').sort_index()[a:]
    if s=='BETHETH': v=pd.Series(1.,x.index)
    else:   # hand-back value: known growth; stand-in = running maximum of the 7-day median, one day old (only looks back)
        v=x.c.rolling(168,min_periods=24).median().cummax().shift(24).ffill().bfill()
    k=x.c/v-1;day=k.resample('D').last().dropna();lo=(x.l/v-1);r=dict(first=str(x.index[0]),worst_close=100*k.min(),days_under_1pct=int((day<-.01).sum()),days=len(day),qv_day_coins=float(x.qv.sum()/len(day)))
    # episodes: bid 1% under value, out at .2%
    ep=[];i=0;L=lo.values;c_=k.values;T_=x.index
    while i<len(x):
        if L[i]<-.01:
            j=i+1
            while j<len(x) and c_[j]<-.002: j+=1
            j=min(j,len(x)-1);ep.append((T_[i],(T_[j]-T_[i]).days,100*(c_[j]+.01-.002),100*c_[i:j+1].min(),float(x.qv.iloc[i])));i=j+1
        else: i+=1
    r['episodes']=[(str(a_),b,round(c__,2),round(m_,2),round(q,1)) for a_,b,c__,m_,q in ep];R[s]=r;print(s,{k_:v_ for k_,v_ in r.items() if k_!='episodes'});print(len(ep),r['episodes'][:14])
json.dump(clean(R),open(OUT+'t4.json','w'),indent=1,default=str)
