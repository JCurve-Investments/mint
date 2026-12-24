import sys;sys.path.insert(0,__file__.rsplit('/',2)[0])
from lib import *
t=cached('design');t['band']=pd.cut(t.c,BANDS,labels=BN); t['g']=100*t.win-t.c; R=[]
for (y,b),x in t.groupby(['yes','band'],observed=True):
    m,s,_=cl(x.g,np.ones(len(x)),x.day); mw,sw,_=cl(x.g,x.n,x.day); R.append((('YES' if y else 'NO'),b,len(x),round(m,2),round(s,2),round(m-tfee(x.c).mean(),2),round(mw,2),round(sw,2)))
print(pd.DataFrame(R,columns=['taker bought','band','trades','gross','se','net','size-weighted','se']).to_string(index=False))
for c in ['Financials','Climate and Weather','Economics','Politics']:
    x=t[t.cat==c];m,s,_=cl(x.g-tfee(x.c),np.ones(len(x)),x.day);mw,sw,_=cl(x.g-tfee(x.c),x.n,x.day);m0,_,_=cl(x.g,np.ones(len(x)),x.day);print(c,'taker net per trade %.2f (%.2f), gross %.2f, net size-weighted %.2f (%.2f)'%(m,s,m0,mw,sw))
