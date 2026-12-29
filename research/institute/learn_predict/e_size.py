"""E1's Bitcoin sized by forecast expected shortfall (5%, 5 days) instead of plain swing. arg: past | worlds"""
from lib import *; from e_loss import fore; import time,pickle; T0=time.time()
def ratio(P,k,h=5):
    """q for each day of the account: known at the midnight before. Shortfall of model k over that of the plain swing, over its own past mean"""
    r=P[1:]/P[:-1]-1; r=np.r_[r,np.zeros(h)]                       # zeros only stand in for days after the end, so that the last days get a forecast; no fit reads them
    out=fore(r,h)[2]; Q={}
    for m in k: z=out[m][:len(P)-1,3]/out['S'][:len(P)-1,3]; z=pd.Series(z); q=(z/z.expanding(30).mean()).fillna(1.).clip(.5,2.).values; Q[m]=np.r_[1.,q]
    return Q
KM=('F','V','C','H')
def sized(M,c):
    P=M.p[::24]; Q=ratio(P,KM); R={}
    for m,q in Q.items(): R[m]=with_btc(M,c,btcq(M,q))[0]
    return R,Q
if __name__=='__main__':
    if sys.argv[1]=='past':
        M=world(); r,l,e,c=base(M); w=btcq(M,np.ones(len(RD)+1)); assert np.allclose(w,c[kb()][0]); O=[]
        for s in range(6):
            Ms=world(s); r,l,e,c=base(Ms); R,Q=sized(Ms,c)
            for m,x in R.items(): O+=[d|dict(hour=s) for d in judge(x,r,Ms.ir,m,s==0)]
            if s==0: print({m:(q.min().round(2),q.max().round(2),q.std().round(3)) for m,q in Q.items()})
        O=pd.DataFrame(O); O.round(3).to_csv('out/size_past.csv',index=False); print(O[O.hour==0].round(2).to_string()); print(O.groupby(['name','start'])[['eqswing','eqfall']].agg(['mean','min','max']).round(2))
    else:
        import scen,pg; calendar(CAL); run.DT=pg.DT; O=[]; X_={}
        for w in scen.WORLDS:
            for h in range(8):
                M,x=scen.make(w,h,47001); c={}; r=account(M,x,E1,c)[0]; ir=M.ir[S0:]; X_[w,h]=(r-M.ir)[S0:]; P=M.p[::24]; Q=ratio(P,('C','H')); o=dict(world=w,h=h,mech=h%4)
                for m,q in Q.items():
                    d={a:b for a,b in c.items() if a[0] in('G','P')}; n=len(c[kb()][0]); wq=btcq(M,q)[:n]
                    if m=='C' and h==0 and x['bad'] is None and not x['late']: assert np.allclose(btcq(M,np.ones(len(P)))[:n],c[kb()][0])
                    d[kb()]=(wq,c[kb()][1]); y=account(M,x,E1,d)[0][S0:]; z,u=eq(y,r[S0:],ir); o['sw_'+m]=cagr(y)-cagr(z); o['fl_'+m]=float(fall(y)-fall(z))
                O.append(o)
        O=pd.DataFrame(O); O.round(4).to_csv('out/size_worlds.csv',index=False); pickle.dump(X_,open('/tmp/lpwork/worlds_x.pkl','wb')); 
        for m in 'CH':
            for k in('sw_','fl_'): a=O.pivot_table(index='world',columns='mech',values=k+m); f=O.groupby('world')[k+m].mean(); g=O.groupby('mech')[k+m].mean(); print(m,k,round(f.mean(),3),'err worlds',round(f.std()/len(f)**.5,3),'err mechanisms',round(g.std()/2,3),'best',f.nlargest(3).round(2).to_dict(),'worst',f.nsmallest(3).round(2).to_dict())
    print(time.time()-T0)
