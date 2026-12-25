"""The five registered designs and the rivals. Side incomes at the reviewers' cautious level (crash +.5 net of idle interest, reserve +.5, SHRIX +3.0 on their own money)."""
from lib import *
WG=gold_hold(); D=pd.date_range('2018-07-01',END); K=crash()
day=lambda W:pd.Series(W.mean(0).reshape(len(DAYS),4).mean(1),DAYS)
W1=W_ex(); W4=W_ex(SPEEDS); M0=mint(btc_hold(),WG); M2=mint(W1,WG); M4=mint(W4,WG)
Rw1=reg_w(); Rw4=sum(reg_w(l) for l in SPEEDS)/4; R1=reg_acct(Rw1,RG); R4=reg_acct(Rw4,RG); C1=R.at(16)
def shared(m,W,a=1.):                      # a = share of the account in exchange-form trend; crash orders use its idle coin money, at most 10% of the account
    idle=(a*.5*(1-day(W))).clip(lower=0); use=np.minimum(.10,idle.shift(1).fillna(0)); return a*m-use*.75*.03/365+K*use/.10, use
def control(x,L=.08,win=180,base=None,cost=.001):
    """size = 2(L - fall)/L, between 0 and 1; fall from the highest value of the last win days; yesterday's value decides"""
    t=(BL if base is None else base).reindex(x.index).values; v=x.values; w=[1.]; o=[]; q0=1.; sz=[]
    for i in range(len(v)):
        pk=max(w[-win:]) if win else max(w); q=min(1.,max(0.,2*(L-(1-w[-1]/pk))/L))
        if abs(q-q0)<.05 and q not in(0.,1.): q=q0
        r=t[i]+q*(v[i]-t[i])-cost*abs(q-q0); q0=q; sz.append(q); o.append(r); w.append(w[-1]*(1+r))
    return pd.Series(o,x.index),pd.Series(sz,x.index)
def parts(raw=False):
    return pd.DataFrame({'ex':M4,'reg':R4,'reserve':RES_ if raw else RES,'cat':CAT_ if raw else CAT}).reindex(D)
def shrunk(z='2021-12-31',risk=.10,by=.5):
    """best reward for risk, Sharpe shrunk half way to the average, links shrunk half way to zero, sum <= 90%, fitted once on data to z"""
    from scipy.optimize import minimize
    P=parts(True)[:z]; e=P.sub(BL.reindex(P.index),axis=0); s=e.std()*365**.5; sh=e.mean()*365/s; sh=(1-by)*sh+by*sh.mean(); C=e.corr().values*.5+np.eye(4)*.5; V=C*np.outer(s,s); mu=(sh*s).values
    f=minimize(lambda w:-w@mu,np.full(4,.2),bounds=[(0,.9)]*4,constraints=[dict(type='ineq',fun=lambda w:.9-w.sum()),dict(type='ineq',fun=lambda w:risk**2-w@V@w)],method='SLSQP')
    return dict(zip(P.columns,f.x.round(2)))
GROWTH=(.9*M2+K).reindex(D); CORE=(.6*R1+.2*RES+.1*CAT+K.reindex(R.CAL)).reindex(D)
def build(w1=None):
    w1=w1 or shrunk(risk=.082); P=parts(); O={}
    O['D1 shrunk weights']=sum(w1[k]*P[k] for k in P)+(.9-sum(w1.values()))*BL.reindex(D)+K.reindex(D)
    O['D2 control rule']=control(GROWTH)[0]
    O['D3 spread trend']=.45*P.ex+.45*P.reg+K.reindex(D)
    s,u=shared(M2,W1); O['D4 shared money']=s.reindex(D)
    s,u=shared(M4,W4,.50); O['D5 joint']=s.reindex(D)+.50*P.reg
    return O
RIV={'MINT':M0.reindex(D),'MINT + 200-day':M2.reindex(D)}
