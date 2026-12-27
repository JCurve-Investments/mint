"""Hand-made tapes: fill price, taker, strictness, dead venue, exit at the bid, four-hour limit."""
import numpy as np
from eng import *
rng=np.random.default_rng(0)
def tape(events,T=600,quiet=100.):
    t=[];p=[];
    for m in range(T): t.append(m*60+30);p.append(quiet*(1+.0002*((m%2)*2-1)))
    t=np.array(t,float);p=np.array(p);q=np.ones(T);a=np.ones(T,bool);X=[(t,p,q,a)]
    for s,e,pr in events: k=(t>=s)&(t<e);p[k]=pr
    return X
def go(X,g,f='C',btc=None,**k):
    T=600;gg=np.zeros(T,bool);gg[g[0]:g[1]]=1;return run(Trades(X,T,0,X[0][0] if btc is None else btc,**k),gg,np.zeros((len(X),T),bool),{f:FORMS[f]})
# 1 falls to 91 at minute 203, back to 100 at 210
X=tape([(203*60,210*60,91.)]);r=go(X,(200,206));assert len(r)==1 and abs(r[0]['e']/(.92*r[0]['ref'])-1)<1e-9 and r[0]['m']==203 and not r[0]['taker'];assert r[0]['px']>=99.9 and 210<r[0]['tx']/60<214,r
# 2 exactly at our price: no fill
P=r[0]['P'];X=tape([(203*60,210*60,P)]);assert not go(X,(200,206))
# 3 already below when the gate opens, reference older: taker at the next trade
X=tape([(202*60,215*60,91.)]);r=go(X,(204,206));assert len(r)==1 and r[0]['taker'] and r[0]['e']==91.,r
# 4 never comes back: out after four hours at the bid
X=tape([(203*60,599*60,90.)]);r=go(X,(200,206));assert r[0]['px']==90. and 443<=r[0]['tx']/60<=446,r
# 5 dead venue: Bitcoin prints nothing from 201 to 219, gate closes at 204, the old order stays and is hit at 210
b=np.array([m*60+30. for m in range(600) if not 201<=m<220]);X=tape([(210*60,215*60,91.)]);assert len(go(X,(200,204),btc=b))==1 and not go(X,(200,204)) and not go(X,(200,204),btc=b,usedead=False)
# 6 sale waits for a trade that hits a bid
X=tape([(203*60,210*60,91.)]);X[0][3][209:214]=False;r=go(X,(200,206));assert int(r[0]['tx']//60)==214,r
# 7 the future does not matter for the fill
X=tape([(203*60,210*60,91.)]);Y=[(X[0][0],X[0][1].copy(),X[0][2],X[0][3])];Y[0][1][204:]*=rng.uniform(.5,2,396);a,b=go(X,(200,206))[0],go(Y,(200,204))[0];assert (a['e'],a['te'],a['below'])[0:2]==(b['e'],b['te'])
print('all 7 pass')
