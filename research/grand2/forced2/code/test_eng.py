"""Planted rebound, no-signal control, future scrambled. Made-up prices for the first two."""
from eng2 import *
rng=np.random.default_rng(1)
def fake(reb,N=60,D=40):
    T=PRE+D*1440+POST;Z=np.zeros((N,T,6),'f4');mk=rng.normal(0,2e-4,T);own=rng.normal(0,6e-4,(N,T));cr=np.arange(PRE+900,PRE+D*1440,1440)
    for t in cr: mk[t-6:t]-=.006;own[:,t]-=rng.uniform(.04,.09,N);own[:,t+1:t+61]+=reb/60
    c=np.exp(np.cumsum(mk+own,1))*10;o=np.roll(c,1,1);o[:,0]=10
    Z[:,:,0]=o;Z[:,:,1]=np.maximum(o,c)*1.0002;Z[:,:,2]=np.minimum(o,c)*.9998;Z[:,:,3]=c;Z[:,:,4]=1e5;Z[:,:,5]=50;return [f'X{i}' for i in range(N)],Z
for reb in(0,.02,.05):
    S,Z=fake(reb);r=fills(S,Z,0,PRE,Z.shape[1]-POST,breadth(Z[:,:,3]),1);print('planted',reb,'fills',len(r),'gain after the fill minute %',round(100*(r.raw-r['mark']).mean(),2),'at 4 h without early exit',end=' ')
    r=fills(S,Z,0,PRE,Z.shape[1]-POST,breadth(Z[:,:,3]),1,half=False);print(round(100*(r.raw-r['mark']).mean(),2))
if len(sys.argv)>2:
    k,m=sys.argv[1:3];S,Z,t0,a,b=load(k,m);C,_,_=old(m) if k=='a' else(Z[:,:,3],0,0);br=breadth(C)
    for lag in(1,0):
        r=fills(S,Z,t0,a,b,br,lag);bad=0
        for q in r.sample(min(25,len(r)),random_state=1).itertuples():
            kk=q.t-lag;C2=np.array(C[:,:q.t+60]);C2[:,kk:]*=rng.uniform(.5,2,C2[:,kk:].shape);z=np.array(Z[q.i,:q.t+60]);z[kk:]*=rng.uniform(.5,2,z[kk:].shape)
            P0=order(Z[q.i],br,lag)[0][q.t];P1=order(z,breadth(C2),lag)[0][q.t];bad+=not(P0==P1)
        print(k,m,'lag',lag,'fills',len(r),'orders changed by scrambling the future:',bad)
