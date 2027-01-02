"""loads the sealed markets; `python3 fresh.py` prints counts only"""
from core import *; import glob,names,pan
def rates(ix,s):
    dt=np.r_[np.diff(ix.values)/np.timedelta64(1,'D'),1.]; t=pan.TB.reindex(ix,method='ffill').fillna(.03).values
    if s.endswith('=F'): return 0*dt
    if s.endswith('=X'):
        a,b=s[:3],s[3:6]
        if a not in pan.RT or b not in pan.RT: return None
        A,B=[pan.rate(z).reindex(ix,method='ffill') for z in(a,b)]; return -((A-B).fillna(0).values)/365*dt
    return (t-(.025 if s[0]=='^' else 0.))/365*dt
def load():
    R={}; why={}
    o=names.old(); K={s:k for s,k in names.KIND.items() if s not in o}; J=[(s,k,'') for s,k in K.items()]
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['m','kind']).drop_duplicates('m'); J+=[(s,'pre','_pre') for s in y.m]
    for s,k,t in J:
        f=W+'y/'+s.replace('^','_').replace('=','_').replace('&','_')+t+'.csv'
        if not os.path.exists(f): continue
        d=pd.read_csv(f,parse_dates=['date']).set_index('date'); d=d[d.index<(pd.Timestamp('1985-01-01') if t else END)]
        if k!='coin2' and len(d): d=d[d.index.dayofweek<5]
        need=500 if k=='coin2' else 1512
        if len(d)<need: why[k]=why.get(k,0)+1; continue
        d['c']=d.adj.where(d.adj>0,d.close); d['cc']=d.close; d['h']=d.high; d['l']=d.low; ix,p,rg,still=clean(d,'coin' if k=='coin2' else 'fx' if s.endswith('=X') else 'x')
        if still.mean()>.5 or len(p)<need: why[k+' dead']=why.get(k+' dead',0)+1; continue
        ppy=365. if k=='coin2' else 252.; ir=rates(ix,s)
        if ir is None: why['no rate']=why.get('no rate',0)+1; continue
        r=np.r_[p[1:]/p[:-1]-1,0.]; cost=.003 if k=='coin2' else .0005 if k in('us','fund','pre') else .0015 if k=='abroad' else .0002 if s.endswith('=X') else .0005
        R[s+t]=dict(kind='other' if k in('fund','futfx') else k,ppy=ppy,ix=ix,p=p,ex=r-ir,cost=cost,rg=rg,still=still)
    return R,why
if __name__=='__main__':
    R,w=load(); pickle.dump(R,open(W+'fresh.pkl','wb')); k=pd.Series({m:v['kind'] for m,v in R.items()}); print(k.value_counts().to_dict(),'left out',w); print({a:(str(min(v['ix'][0] for v in R.values() if v['kind']==a).date()),round(sum(len(v['p'])/v['ppy'] for v in R.values() if v['kind']==a))) for a in k.unique()}); print('range known',{a:round(float(np.mean([np.isfinite(v['rg']).mean() for v in R.values() if v['kind']==a])),2) for a in k.unique()})
