"""Engineered versions step by step, alone and together (past), then forecasts on one basis with own statistics."""
import sys; sys.path[:0]=['/home/user/mint/research/engineer/lab','/home/user/mint/research/round4/final/code']; sys.dont_write_bytecode=True
import eng,cand
from cand import *
_D=(eng.DAYS,eng.ND,eng.D0)
import lab
for m_ in(eng,cand): m_.DAYS,m_.ND,m_.D0=_D
OX=REP+'engineer/core/out/'; M=world(); MR=world('real'); I=allin(M); IR=allin(MR); D=pd.date_range(A,Z)
def r(mm,ii,K_,A_=False,**kw):
    old=eng._v2; eng._v2=lab._v2r if A_ else old
    try: R=eng.v2(mm,ii[K_],**kw)
    finally: eng._v2=old
    x=ret(R); z=R[A:Z]; low=np.minimum(R['low'].values[1:]-1,0); i0=DAYS.get_loc(T(A)); return x,cagr(x[A:Z]),fall(x[A:Z]),lowfall(x[A:Z].values,low[i0:i0+len(D)]),100*((z['T']+z.D.clip(upper=0))/z.E).min(),R.closed.iloc[-1],100*(((R.cx+R.D.clip(lower=0))/R.E)[A:Z]*.5+(R.K/R.E)[A:Z]/3).max()
ch=dict(ffee=.0015)   # coin fund at .15%
S=[('5 as published','l',False,{}),('+ corrected brake','e',False,{}),('+ reopen only after refill','l',True,{}),('+ coins .30','l',False,dict(S=.30)),('+ cheaper coin fund','l',False,ch),('all together','e',True,dict(S=.30)|ch),('all together, coins .375','e',True,ch),('all together, crash dollars .05','e',True,dict(S=.30,crash=.05)|ch),
   ('GROWTH as published','l',False,dict(k=.9)),('GROWTH all together','e',True,dict(k=.9,S=.30)|ch),('refined MINT as published','m',False,dict(crash=0)),('refined MINT, reopen rule + cheaper fund','m',True,dict(crash=0)|ch)]
rows=[];X={}
for n,k,a,kw in S:
    q=r(M,I,k,a,**kw); qr=r(MR,IR,k,a,**kw); X[n]=q[0]; rows.append((n,)+q[1:]+(qr[1],qr[2],cagr(q[0][LG:Z]),fall(q[0][LG:Z])))
Q=pd.DataFrame(rows,columns='version ret fall fall_day lowest_free_cash closed worst_one_exchange ret_realfund fall_realfund ret2015 fall2015'.split()); Q.to_csv(OX+'versions.csv',index=False,float_format='%.2f'); pd.set_option('display.width',220); print(Q.round(2).to_string())
pd.DataFrame(X).loc[A:Z].to_csv('/tmp/w/versions_daily.csv')
