"""Component removal, equal-risk comparison, corrected brake (Q1, Q3). Past window only."""
import sys; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); sys.dont_write_bytecode=True
from cand import *
OX=REP+'engineer/core/out/'; os.makedirs(OX,exist_ok=True)
M=world(); I=allin(M); P=past(M,I,share9=.58); D=pd.date_range(A,Z); ir=pd.Series(M.ir,DAYS)[D].values
ex=lambda x:x-ir; sw=lambda x:ex(x).std(ddof=1)*36500**.5*10**.5/10**.5*(100**.5)/10 if 0 else 100*ex(x).std()*365**.5
IX=cb(len(D),2000,seed=11)
def scale(x,s): return ir+ex(x)*s
def pair(a,b,k=None):
    """a less b with b set to a's swing (size solved again in every redrawn history)"""
    f=lambda xa,xb,c: cagr(xa)-cagr(c+(xb-c)*(((xa-c).std(-1)/(xb-c).std(-1))[...,None] if xa.ndim>1 else (xa-c).std()/(xb-c).std()))
    g=f(a,b,ir); e=f(a[IX],b[IX],ir[IX]); return g,e.std(),(e<=0).mean()
def row(x,low=None): e=ex(x); return dict(ret=cagr(x),fall=fall(x),swing=sw(x),sharpe=e.mean()/e.std()*365**.5)
nob=dict(m=inputs(M,nob=True),l=inputs(M,True,nob=True),e=inputs(M,True,True,nob=True)); nog=dict(m=inputs(M,nog=True),l=inputs(M,True,nog=True),e=inputs(M,True,True,nog=True)); nobr=dict(m=inputs(M,brake=9.),l=inputs(M,True,brake=9.),e=inputs(M,True,True,brake=9.))
g=lambda K_,b,**kw:ret(v2(M,I[K_] if b is None else b[K_],**kw))[D].values
R={}; base={n:P[n].r[D].values for n in '123456'}
V={'2':('m',dict(crash=0)),'4':('l',dict(k=.9)),'5':('l',{}),'6':('e',{})}
for n,(k,kw) in V.items():
    R[n,'no Bitcoin trend (pair stays)']=g(k,nob,**kw); R[n,'no gold trend']=g(k,nog,**kw); R[n,'no brake']=g(k,nobr,**kw)
    if n!='2': R[n,'no crash orders']=g(k,None,**(kw|dict(crash=0))); 
    if n in '45': R[n,'no 200-day rule']=g('m',None,**kw)
    if n=='6': R[n,'no 200-day rule']=ret(v2(M,inputs(M,False,True),**kw))[D].values; R[n,'old brake']=base['5']
    R[n,'no hedged pair (coins = trend, S=0 not run)']=None
c=lambda i=I['l'],**k:fundtrend(M,i,**k).r
core=lambda t,res=.2,cr=.1,b=.1:pd.Series(.6*t+(res*M.res if res else .2*M.ir)+cr*M.kd+(.1-cr)*M.ir*0+b*M.ir,DAYS)[D].values
t=fundtrend(M,I['l']).r
R['3','no Bitcoin trend (pair stays)']=core(fundtrend(M,I['l'],nob=True).r); R['3','no gold trend']=core(fundtrend(M,nog['l']).r); R['3','no brake']=core(fundtrend(M,nobr['l'],brake=9.).r); R['3','no 200-day rule']=core(fundtrend(M,I['m'],ma=False).r); R['3','no crash orders']=pd.Series(.6*t+.2*M.res+.2*M.ir,DAYS)[D].values; R['3','no reserve']=pd.Series(.6*t+.3*M.ir+.1*M.kd,DAYS)[D].values; R['3','corrected brake added']=core(fundtrend(M,I['e'],ev=True).r)
# original MINT
rec=lambda i:record(M,i)[0][D].values
R['1','no Bitcoin trend (pair stays)']=rec(nob['m']); R['1','no gold trend']=rec(nog['m']); R['1','no brake']=rec(nobr['m'])
out=[]
for n in '123456': out.append(dict(cand=n,part='whole')|row(base[n]))
for (n,p),x in R.items():
    if x is None: continue
    a,e,q=pair(base[n],x); r=row(x); out.append(dict(cand=n,part=p)|r|dict(part_adds_ret=cagr(base[n])-r['ret'],part_adds_fall=fall(base[n])-r['fall'],eq_swing_gain=a,err=e,p=q))
O=pd.DataFrame(out).sort_values(['cand','part'],key=lambda s:s.replace({'whole':'0'})); O.to_csv(OX+'parts.csv',index=False,float_format='%.2f'); pd.set_option('display.width',220,'display.max_rows',99); print(O.round(2).to_string())
S=[]
for a,b in (('6','5'),('5','2'),('6','2'),('4','2'),('3','2'),('2','1'),('5','4'),('6','4')): x,e,q=pair(base[a],base[b]); S.append((a,b,x,e,q,cagr(base[a])-cagr(base[b])))
import itertools
bh=.5*(M.p[24::24]/M.p[:-1:24]-1); gg=I['m'].pg; gr=np.r_[0,gg[1:]/gg[:-1]-1]; BH=pd.Series(bh+.5*gr,DAYS)[D].values; B1=pd.Series(M.p[24::24]/M.p[:-1:24]-1,DAYS)[D].values
R9=P['L'].r[D].values
for a in '123456':
    x,e,q=pair(base[a],BH); S.append((a,'half Bitcoin half gold',x,e,q,cagr(base[a])-cagr(BH)))
print(pd.DataFrame(S,columns='a b gain_equal_swing err p raw'.split()).round(2).to_string()); pd.DataFrame(S,columns='a b gain_equal_swing err p raw'.split()).to_csv(OX+'equal_risk.csv',index=False,float_format='%.3f')
