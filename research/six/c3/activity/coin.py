"""Control: sizes 1.5 / .5 by coin toss. How much loss is 'saved' at equal swing with no information?"""
from act import *
for nm,e in(('gold exam breaks',pd.read_pickle('/tmp/g7/tk/ev_XAUUSD.pkl')),('gold dev breaks',pd.read_pickle('/tmp/g7/tk/ev_dev.pkl'))):
    e=e.dropna(subset=['qA','r5']); g=((e.r5-2e-4)/e.sw).values; i=np.unique(e.D.dt.to_period('M').astype(str),return_inverse=True)[1]; s0=np.bincount(i,g).std(); top=np.argsort(-g)[:10]; Z=[]
    for _ in range(2000): w=np.where(rng.random(len(g))<.5,1.5,.5); f=s0/np.bincount(i,w*g).std(); Z.append((100*(1-(w*np.minimum(g,0)).sum()*f/np.minimum(g,0).sum()),100*f*(w*g)[top].sum()/g[top].sum()))
    Z=np.array(Z); led('control','coin toss loss saved %',nm,(Z[:,0].mean(),Z[:,0].std(),len(g)),f'best ten kept {Z[:,1].mean():.0f}%; passes both marks {np.mean((Z[:,0]>=10)&(Z[:,1]>=90)):.2f}')
