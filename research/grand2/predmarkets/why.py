import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *
t=cached('design').sort_values('ts',kind='stable').reset_index(drop=True)
t['band']=pd.cut(t.c,BANDS,labels=BN); t['g']=100*t.win-t.c
t['cum']=t.groupby('ticker',observed=True).n.cumsum()-t.n
t['cb']=pd.cut(t.cum,[-1,0,100,1000,10000,1e12],labels=['first','<100','<1k','<10k','>10k'])
def tab(x,by,w=None):
    r=x.groupby([by,'band'],observed=True).agg(c=('c','mean'),w=('win','mean'),n=('c','size')); return ((r.w*100-r.c).unstack().round(2))
print('every trade equal, by contracts already traded');print(tab(t,'cb'));print(t.groupby('band',observed=True).g.mean().round(2).to_dict())
f=t.drop_duplicates(['ticker','yes','band']); print('first in band, by contracts already traded');print(tab(f,'cb'));print(f.groupby(['cb','band'],observed=True).size().unstack())
f=f.assign(sz=pd.cut(f.n,[0,5,25,100,1000,1e9]));print('first in band by size');print(tab(f,'sz'))
print('by category');print(tab(f,'cat')[['1-5','6-10','81-90','91-95','96-99']])
e=t.groupby('band',observed=True); 
for b,x in e:
    m,s,k=cl(x.g,np.ones(len(x)),x.day); print(b,'every trade',round(m,2),round(s,2))
x=t[(t.c<=5)].drop_duplicates(['ticker','yes']);x=x[x.win];print(x[['ticker','ts','close','c','n']].sample(15,random_state=1).to_string())
