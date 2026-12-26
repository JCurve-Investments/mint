"""new-contract shorts as a book: each event .25% of the account (equal), daily, spent data; link with MINT and with Bitcoin"""
from c23 import *
cd=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True)
def bk(w=.0025,**k):
    t,ps=run(EV,**(dict(stop=2.)|k));s=pd.concat(ps,axis=1).sum(axis=1)*w;s=s.reindex(pd.date_range('2020-02-01',E)).fillna(0);n=pd.concat(ps,axis=1).notna().sum(axis=1).reindex(s.index).fillna(0);return s,n
def st1(s,L=91): n=len(s)//L;v=s.values[-n*L:].reshape(n,L).mean(1);return dict(pts=float(36500*s.mean()),se=float(36500*v.std(ddof=1)/n**.5),swing=float(100*s.std()*365**.5),fall=float(100*mdd(s.values)),worst=float(100*s.min()))
if __name__=='__main__':
    R={}
    for nm,k in(('Bitcoin hedge',{}),('old-coin hedge',dict(hedge='alt'))):
        s,n=bk(**k);s.to_csv(O+f't5_book_{k.get("hedge","btc")}.csv');r=st1(s);r['since2023']=st1(s['2023':]);r['open_mean'],r['open_max']=float(n['2021':].mean()),float(n.max());r['years']={y:float(36500*s[str(y)].mean()) for y in range(2020,2026)}
        for c_ in('Refined CORE','Full trend + crash orders'): i=s.index.intersection(cd.index);r['link '+c_]=float(np.corrcoef(s[i],cd[c_][i])[0,1]);r['link month '+c_]=float(np.corrcoef(s[i].resample('ME').sum(),cd[c_][i].resample('ME').sum())[0,1])
        r['link btc']=float(s.corr(bt.reindex(s.index)));q=base.reindex(s.index).fillna(0);X=np.column_stack([np.ones(len(s)),bt.reindex(s.index).fillna(0),q]);b=np.linalg.lstsq(X,s.values,rcond=None)[0];r['betas btc, old coins']=b[1:].tolist();u=s-X[:,1:]@b[1:];r['left after markets']=st1(u);R[nm]=r;print(nm,json.dumps(clean(r)))
    json.dump(clean(R),open(OUT+'t5_book.json','w'),indent=1,default=float)
