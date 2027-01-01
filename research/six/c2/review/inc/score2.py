"""design 2. score2.py dev|open [signal out side]"""
import sys,pickle; from lib2 import *
A,Z=('2017-01-01','2025-03-20') if sys.argv[1]=='open' else ('2009-01-01','2016-12-29')
FZ=tuple(sys.argv[2:5]); X={m:hd.load(m)[:'2016-12-31 12:00' if sys.argv[1]=='dev' else '2025-06-30'] for m in US}; best=None; S={}
for sig in('day','hour'):
    for out in(180,570):
        TT={m:tr2(x,Z,sig,out) for m,x in X.items()}; TT={m:T[T.index>=A] for m,T in TT.items()}
        for side in('both','falls'):
            s=[st(bk2(TT,side,k)) for k in(0,1,2)]; c=(sig,str(out),side); S[c]=(s[1][1],TT); d=bk2(TT,side)-bk2(TT,side,1,True)
            print('FROZEN' if c==FZ else '      ',*c,'gross bp %+.2f (%.2f)'%bpp(TT,side),'| Sharpe gross %+.2f (t %+.1f) net %+.2f (t %+.1f) twice %+.2f (t %+.1f)'%sum(s,()),'| over always-long t %+.1f'%st(d)[1],'sd hold %.0f bp'%TT['spxusd'].ret.std())
if not FZ: FZ=max(S,key=lambda c:S[c][0]); print('best',FZ)
TT=S[FZ][1]; side=FZ[2]; b=bk2(TT,side); pickle.dump((TT,b),open(f'/tmp/rev_inc2_{sys.argv[1]}.pkl','wb')); print('by year, net, swings:',b.groupby(b.index.year).sum().round(1).to_dict(),'market bp',{m:np.round(bpp({m:T},side),1).tolist() for m,T in TT.items()})
for a,z in(('2017','2020-12-31'),('2021','2025-12-31')):
    if sys.argv[1]=='open': print(a,z,'net Sharpe,t',np.round(st(b[a:z]),2),'gross bp',np.round(bpp(TT,side,a,z),2))
R={}
for k in range(1,48):
    P={m:tr2(x,Z,FZ[0],int(FZ[1]),30*k-1440*(k>23)) for m,x in X.items()}; P={m:T[T.index>=A] for m,T in P.items()}; P={m:T for m,T in P.items() if len(T)>.6*len(TT[m])}
    if P: R[30*k]=(bpp(P,side)[0],st(bk2(P,side,0))[0])
R=pd.DataFrame(R,index=['bp','sh']).T; print(f'placebo {len(R)}: bp rank {1+(R.bp>bpp(TT,side)[0]).sum()}, gross Sharpe rank {1+(R.sh>st(bk2(TT,side,0))[0]).sum()}; mean bp {R.bp.mean():.2f}')
