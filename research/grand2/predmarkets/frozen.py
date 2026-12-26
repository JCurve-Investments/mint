"""The frozen rules, used on both blocks."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from sim import *
def rules(t):
    A=ruleM(t);T=ruleT(t); o={}
    z=pick(T,50,0,1e9); hot=z.cat.isin(['Transportation','Health'])
    o['T']=z[hot&(z.c>=65)]
    o['R1 taker buys NO at 50-64']=z[~z.yes&(z.c<65)]
    m=A[A.cat.isin(['Health','Economics'])&(A.q<=5)]
    o['M strict']=m[m.strict>0]; o['M touch']=m
    a5=A[(A.q<=5)&(A.hrs>24)]; o['R2 slow, touch']=a5; o['R2 slow, strict']=a5[a5.strict>0]
    return o
def net(k,v,stress=False):
    if k[0]=='M' or k[:2]=='R2': return v.g-(mfee(v.q,None,True)*(2 if stress else 1) if stress else mfee(v.q,v.ts))
    return v.g-tfee(v.c2)*(2 if stress else 1)-(1 if stress else 0)
if __name__=='__main__':
    which=sys.argv[1]; t=cached(which); o=rules(t); R=[]
    for k,v in o.items():
        s=stat(net(k,v),v.stake,v.day,v.event); st=stat(net(k,v,True),v.stake,v.day,v.event); gr=stat(v.g,v.stake,v.day,v.event)
        d=net(k,v).groupby(v.day).sum().sort_values(ascending=False); sz=(v['size'] if 'size' in v else v['touch' if 'touch' in k else 'strict']); w=np.minimum(sz,500)
        mw,sw,_=cl(net(k,v)/v.stake*100,w*v.stake,v.day)
        R.append(dict(rule=k,**{x:s[x] for x in('bets','days','events','ret','se')},gross=gr['ret'],stress=st['ret'],less_best5=d.iloc[5:].sum()/v.stake.sum()*100,sizew=mw,se_w=sw,med_size=sz.median(),stake_usd=(sz*v.stake).sum()/100))
    R=pd.DataFrame(R); R.to_csv(__file__.rsplit('/',1)[0]+f'/out/frozen_{which}.csv',index=False,float_format='%.3f'); pd.set_option('display.width',220); print(R.round(2).to_string(index=False))
