"""value to MINT: return at the same typical fall, past level and planning level"""
from t2 import *
cd=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True);tb=cd['T-bills']
sh5=pd.read_csv(O+'t5_book_btc.csv',index_col=0,parse_dates=True).iloc[:,0]/.0025
A=pd.concat([pd.read_csv(O+f'm40_{t}.csv',index_col=0,parse_dates=True) for t in('seen13','fresh')],axis=1).mean(axis=1)
v3=pd.read_csv(O+'t3.csv',index_col=0,parse_dates=True).iloc[:,0]
def lev(x,m): return x-x.mean()+m/36500          # same path, chosen yearly mean (points on its own unit)
def typ(z): return float(np.median(mdd(z.values[boot(len(z),1000)])))
def at(base,new,c_):
    f=typ(base);g=lambda k:typ(c_+k*(new-c_));lo,hi=.2,3.
    for _ in range(18): m=(lo+hi)/2;lo,hi=(m,hi) if g(m)<f else (lo,m)
    return 100*float(cagr(c_+lo*(new-c_))),100*f,lo
R={}
for b in('Refined CORE','Full trend + crash orders'):
    for lvl in('past','plan'):
        for nm,parts in(('nothing',[]),('new-contract shorts, .25% each',[('s',.0025)]),('new-contract shorts, .5% each',[('s',.005)]),('staked pair, 20% of the account',[('p',.2)]),('variance, half bitcoin half ether',[('v',.00037*100/2)]),('shorts .5% + pair 20%',[('s',.005),('p',.2)])):
            a='2022-01-01' if any(q[0]=='p' for q in parts) else '2021-04-26'
            a='2022-01-01';z=cd[b][a:];c_=tb[a:];ex=z-c_
            if lvl=='plan': ex=ex-ex.mean()+ex.mean()*0+(({'Refined CORE':8.,'Full trend + crash orders':13.}[b])-36500*c_.mean())/36500
            B_=c_+ex;y=B_.copy()
            for k,w in parts:
                s=dict(s=sh5,p=A,v=v3)[k].reindex(z.index).fillna(0);m=36500*s.mean()
                if lvl=='plan': m={'s':.5*36500*sh5.mean()-0*1.,'p':1.0-.8,'v':0.}[k]
                y=y+w*(s-s.mean()+m/36500)
            r=at(B_,y,c_);r0=100*float(cagr(B_));R[f'{b}|{lvl}|{nm}']=dict(base=r0,at_same_fall=r[0],gain=r[0]-r0,typical_fall=r[1],unscaled=100*float(cagr(y)));print(b,lvl,nm,{k:round(v,2) for k,v in R[f'{b}|{lvl}|{nm}'].items()})
json.dump(clean(R),open(OUT+'value.json','w'),indent=1)
