"""Past: each candidate less the plain rival (refined MINT + 200-day, resized to the same swing), 91-day errors. Trace of the floor gap. Closings."""
from sim import *; O={}
X=pd.read_csv(OUT+'daily.csv',index_col=0,parse_dates=True); t=X['T-bills'].values; M=world(); I=allin(M); L=ret(v2(M,I['l'],crash=0))[A:Z].values-t; J=cb(len(t),2000); C=pd.read_csv(OUT+'candidates.csv')
g,s=[],[]
for n in C.candidate:
    e=X[n].values-t; f=lambda e,l:36500*(e.mean(-1)-e.std(-1)/l.std(-1)*l.mean(-1)); g.append(f(e,L)); s.append(f(e[J],L[J]).std()); O[n]=[g[-1],s[-1]]; print(f'{n:52s} {g[-1]:6.2f} ({s[-1]:.2f})')
C['past_gain_over_rival_equal_swing']=g; C['past_gain_error']=s; C.to_csv(OUT+'candidates.csv',index=False,float_format='%.2f')
S=shapes(M,I); S.X[1]=S.X[0]; S.sl=np.zeros((4,len(S.X[0].ir))); SG=np.round(np.arange(.02,1.0001,.02),2)
r=run(S,[dict(O=1)]+[dict(O=s) for s in SG],FL=[.10]+[0]*len(SG),B=4000,mid=14.,sd=4.6)
f=r[0][:,3]; R=np.median(r[1:,:,2],1); O['floor 10%, MINT alone, 14%, ten years, days since 2015 only']=dict(ret=np.median(r[0][:,2]),typical=np.median(f),bad=np.quantile(f,.95),same_typical=np.median(r[0][:,2])-np.interp(np.median(f),np.median(r[1:,:,3],1),R),same_bad=np.median(r[0][:,2])-np.interp(np.quantile(f,.95),np.quantile(r[1:,:,3],.95,axis=1),R)); print(pl(O['floor 10%, MINT alone, 14%, ten years, days since 2015 only'])); save('s7',O)
