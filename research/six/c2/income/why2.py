# the last hour in 5-minute pieces, gross bp per unit sign; to the close only (after-close pieces: to 2016 ONLY)
from lib import *; import pickle
A=pickle.load(open('/tmp/inc_dev.pkl','rb')); B=pickle.load(open('/tmp/inc_open.pkl','rb')); O={}
for m in M:
    if M[m][0]=='currency': continue
    x=hd.load(m)
    for nm,T,offs in(('to2016',A[m],range(-60,61,10)),('2017on',B[m],range(-30,1,10))):
        P={o:clock(x,T.index,m,o) for o in offs}; l=list(offs); s=np.sign(T.sig)
        for a,b in zip(l,l[1:]): O.setdefault((M[m][0],nm,a),[]).append(1e4*s*np.log(P[b]/P[a]))
for k,v in O.items():
    r=pd.concat(v).dropna(); q=(r-r.mean()); q=q.groupby(q.index.to_period('M')).sum(); print(k,f'{r.mean():+.2f} ({(q**2).sum()**.5/len(r):.2f})')
