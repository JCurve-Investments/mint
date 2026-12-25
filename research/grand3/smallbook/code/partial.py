"""How much of the 10% must stand ready? Form C on USDT pairs 1 to 250 (spent data, measurement). Part A ready, the rest arrives L minutes after the call and goes back one hour after the last call."""
import sys;sys.dont_write_bytecode=True;sys.path.insert(0,'/home/user/w/r/research/grand3/smallbook/code')
from crash_d import *
V=[(1.,0,.25)]+[(a,L,c) for a in(.5,.25,.1,0.) for c in(.25,.10) for L in(5,15,60)];R=[];N={v:0 for v in V};aw={v:0 for v in V};tot=0
ms=[str(p) for p in pd.period_range('2020-08','2025-06',freq='M')][int(sys.argv[1])::2]
for m in ms:
    S,Zb,t0=bars('b',m);T0,TT=month(m);br=gate(m,'b').copy();br[PRE+TT:]=0;br[:PRE]=0;tot+=TT
    try: Sc,Zc,_=bars('c',m);k=[i for i,s in enumerate(Sc) if s not in S];Z=np.concatenate([Zb,Zc[k]]);S=S+[Sc[i] for i in k]
    except FileNotFoundError: Z=Zb
    cf,cv,cl=prepare(Z);U=Z[:,:,[0,1,2,4]].astype('f8');T=Z.shape[1];one=np.ones(T)
    for v in V:
        a,L,c=v;cap=np.full(T,.05*a)
        if a<1:
            call=np.flatnonzero(np.nan_to_num(br)>=c);last=-10**9;st=0;here=np.zeros(T,bool)
            for i in call:
                i+=1                       # known one minute later
                if i>last+60: st=i+L;N[v]+=1;aw[v]+=L
                last=i;here[st:min(T,i+61)]=True if i+61>st else False;aw[v]+=0
            cap[here]=.05;aw[v]+=int(here.sum())
        for l,dep in enumerate((.08,.16)):
            x=run2(Z,U,cf,cv,cl,br,one,PRE,T,dep,1.,.005,cap,240,.001,.25,False,0)
            for r in x: R.append((v,m,t0+int(r[0]),l,r[6]/r[2]-1-(.0025 if r[4]>0 else .001)-.0025,r[7]))
    print(m,len(S),len(R),flush=True)
r=pd.DataFrame(R,columns='v m t leg net flow'.split());r['v']=r.v.astype(str);r.to_parquet(f'/home/user/w/run/r3/smallbook/partial_{sys.argv[1]}.parquet');json.dump({str(v):(N[v],aw[v],tot) for v in V},open(f'/home/user/w/run/r3/smallbook/partial_{sys.argv[1]}.json','w'))
