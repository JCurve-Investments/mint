"""autopsy of the worst worlds and the price of structural protections (description only, one form each, nothing tuned)"""
from adversary import *; from run_adv import O; import fbank; from table4 import adv
def led(M,x,c): 
    I=inp(M,x,c,**D2B); return ledger(M,I,None,crashrest(M.kd,5),1,**(dict(k=1.,coins=.375,crash=.1,mult=x['mult'])|x['ev'])),I
def need(L):
    """the price multiple inside a day that closes the short, money not yet moved"""
    P=1.; cx,q,D,E=L[:,5],-L[:,7],L[:,4],L[:,CI]; a=q*1.01-.95*cx; return np.where(q<=.01*E,np.inf,np.where(a<=0,np.inf,(q+D)/np.where(a<=0,1,a)))
def main():
    real=pd.Timestamp('2015-10-01'); i0=24*RD.get_loc(real); p=REAL.p[i0:]; H=REAL.H[i0:]
    print('real, since Oct 2015: largest rise from an hour to the highest price in the next 24/48/96 h:',[round(float(max(H[k:len(p)-n+k].__truediv__(p[:len(p)-n]).max() for k in range(n))),2) for n in(24,48,96)])
    f=pd.Series(REAL.fund,RD[:len(REAL.fund)]); f=f[f.index>='2016-06-01']; print('real funding % a year: lowest mean of 30/90/365 days',[round(100*float(f.rolling(n).mean().min()),1) for n in(30,90,365)],'on',[str(f.rolling(n).mean().idxmin())[:10] for n in(30,90,365)])
    print('--- a07: what the rest saves and misses, points of the account a year'); Z=[]
    for h in range(160):
        M,x=make('a07 the rest misses the rebounds',h); cr=crashrest(M.kd,5); off=(cr==0); k=M.kd[S0:]; o=off[S0:]; Z.append((10*k[o&(k>0)].sum()/3*1,10*k[o&(k<0)].sum()/3,10*k[k<-.01].sum()/3,100*o.mean()))
    print(dict(zip(['paying days missed','losing days avoided','first days, lost anyway','% of days resting'],np.mean(Z,0).round(2))))
    print('--- a08: the day of the failure and the 4 after, points of the account'); Z=[]
    for h in range(160):
        M,x=make('a08 exchange fails when D2 is largest',h); L,I=led(M,x,{}); e=int(x['ev']['ev'])//24; E=L[e,CI]; phi=x['ev']['phi']; k=x['ev']['evK']; q=L[e]/E*100; Z.append((I.wb[4*e:4*e+4].mean()*50,q[5],q[6],q[7],q[2],q[4],phi*q[5],k*q[2],100*(L[e+1,CI]/E-1),100*(L[min(e+5,DT),CI]/E-1),100*(M.p[24*(e+1)]/M.p[24*e]-1),100*max(1-L[e:e+31,CI].min()/E,0)))
    print(pd.DataFrame(Z,columns='wanted coins_exch coins_funds short crash$ cash_exch lost_coins lost_crash$ day five_days btc_day low30'.split()).describe().loc[['mean','50%','max','min']].round(1).to_string())
    print('--- a09: closing of the short'); Z=[]
    for h in range(160):
        M,x=make('a09 squeeze closes the short, then falls back',h); L,I=led(M,x,{}); n=need(L); cl=np.flatnonzero(np.diff(L[:,CX])>0); cl=cl[cl>=S0]
        for d in cl: E=L[d,CI]; Z.append((h,n[d],(M.H[24*d:24*d+24].max()/M.p[24*d]),100*L[d,5]/E,100*L[d,7]/E,100*(L[d+1,CI]/E-1),-100*max(L[d,5]+min(L[d,4],0),0)/E))
    z=pd.DataFrame(Z,columns='h need high coins_exch short engine_loss_day bound'.split()); print(len(z),'closings in',z.h.nunique(),'of 160 histories'); print(z.describe().loc[['mean','min','25%','50%','75%','max']].round(2).to_string())
    for w in O:
        N=np.concatenate([need(led(M,x,{})[0])[S0:] for M,x in(make(w,h) for h in range(60))]); print(w,'rise inside a day needed to close the short, lowest 1/1000, 1%, 5%, 25%, median:',np.quantile(N,[.001,.01,.05,.25,.5],method='lower').round(2))
    D2=CYC3['D2']; V={'D2':D2,'D1':CYC3['D1'],'D2 no rest':dict(D2,rest=0),'D2 both cuts':dict(D2,NS=0.),'D2 no crash$':dict(D2,crash=0.,rest=0),'D2 half coins':dict(D2,coins=.1875),'D1 3 hours':dict(CYC3['D1'],shift=(-5,-2,0)),'X1':{},'X0':dict(G=0.)}; R=[]
    for w in WORLDS+O:
        for h in range(120):
            M,x=make(w,h)
            for q,t in fbank.run_(M,x,V|{k:v for k,v in RIVS.items() if k[:2]=='X1'}).items(): R.append(dict(world=w,h=h,mech=h%4,name=q)|t)
    R=pd.DataFrame(R); R.to_pickle('/tmp/fu/adv_why.pkl'); 
    if (R.ret.isna()).any(): print('nan',R[R.ret.isna()].groupby(['world','name']).size())
    g=R.groupby(['world','name']); N=list(V)[:-1]; pd.set_option('display.width',250)
    print('RETURN'); print(g.ret.mean().unstack()[N].round(2).to_string()); print('TYPICAL FALL'); print(g.fall.median().unstack()[N].round(1).to_string()); print('AGAINST SMALLER X1'); print(adv(R,['world']).pivot(index='world',columns='name',values='adv_X1')[N].round(2).to_string())
if __name__=='__main__': main()
