"""Events of question 1 and 6: hours in which a coin fell more than 3 of its own hourly swings and 2%. Features known at the hour's end, outcomes from later opens."""
from com import *
def events(ss,delay=1,hold=24):
    W=panel(ss+[s for s in('BTCUSDT',) if s not in ss]);c=np.log(W['c']);r=c.diff();sd=r.rolling(720,min_periods=360).std().shift(1);med=r.median(axis=1)
    o=np.log(W['o']);ent=o.shift(-1-delay);out=o.shift(-1-delay-hold);lo=np.log(W['l']).rolling(hold).min().shift(-delay-hold);R=out-ent;Rm=R.median(axis=1);qv=np.log(W['qv'].where(W['qv']>0));q30=qv.rolling(720,min_periods=360).median().shift(1)
    H=(r<-3*sd)&(r<=np.log(.98));A=H.values;last=np.full(A.shape[1],-10**9);E=[]
    for i in np.flatnonzero(A.any(1)):
        for j in np.flatnonzero(A[i]):
            if i-last[j]>=24: E.append((i,j));last[j]=i
    i,j=np.array(E).T;g=lambda X:X.values[i,j];S=np.array(W['c'].columns)
    e=pd.DataFrame(dict(t=W['c'].index.values[i],s=S[j],fall=g(r),sd=g(sd),prev24=g(c.shift(1)-c.shift(25)),med=med.values[i],btc=r['BTCUSDT'].values[i],vr=g(qv-q30),sell=1-g(W['tb']/W['qv']),lvol=g(q30),R=g(R),Rm=Rm.values[i],low=g(lo-ent),wait=g(ent-c)))
    e=e[(e.s!='BTCUSDT')&(e.t+1+delay+hold<END)].reset_index(drop=True);e['day']=e.t//24;d=e.sd*hold**.5;e['y']=((e.R-e.Rm)/d).clip(-5,5);e['yraw']=(e.R/d).clip(-5,5);e['big']=(e.low<-2*d).astype(float);e['z']=-e.fall/e.sd
    return e
def basex(e): return np.c_[rk(e.z),rk(e.prev24/e.sd),rk(e.med/e.sd),rk(e.btc/e.sd),rk(e.vr),rk(e.sd),rk(e.sell),rk(e.lvol)]
