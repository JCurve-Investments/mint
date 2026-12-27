"""What takes the 33% down, and what it costs. python3 -B ladder33.py -> out/ladder33.csv"""
from train import *; import worlds2
J=JOBS['ladder']|{'C2':C_['C2'],'F1L':C_['F1L'],'no brake':dict(brake=9.),'brake at 10%':dict(brake=.10),'shield at 70':dict(F1=1.,C2=5.,k=.7)}
def irregular(g,h):
    """autopsy's irregular twin: 18 up, 13 down on average"""
    rng=np.random.default_rng([4242,18,13,1,g,h]); o=gen.GEN[g](rng); x=dict(fund=np.full(DT,.03),mult=1.,late=0,bad=None,ev={},hurt=None); t=W0; q=True
    while t<LT: m=18 if q else 13; d=max(int(round(np.exp(rng.uniform(np.log(m/4.7),np.log(m*3.4))))),1); y=.035*d**.5*rng.uniform(.75,1.25)*(1 if q else -1); e=min(t+d,LT); gen.force(o,t,e,y*(e-t)/d); t=e; q=not q
    gen.force(o,W0,LT,0.); worlds2.gold_paced(o,W0,LT); M=finish(o,x); M.fund=worlds2.funding(o,rng); return M,x
O=[]
for nm,mk in {'the 33% market':lambda h:worlds2.make('false_breakouts',1+h%2,h//2),'irregular twin':lambda h:irregular(1+h%2,h//2),'my false breakouts':lambda h:make(WORLDS[h%4],h//4*1+h%4 if False else h//4,11001,1),'my ordinary':lambda h:make(WORLDS[-3+h%3],h//3,11001,1)}.items():
    R,F,_,_=study(mk,J,96)
    for j,k in enumerate(J): O.append(dict(market=nm,name=k,ret=cagr(R[:,j]).mean(),fall=np.median(fall(R[:,j])),fall90=np.quantile(fall(R[:,j]),.9),tbill=cagr(F).mean()))
D=pd.DataFrame(O); D.to_csv('out/ladder33.csv',index=False,float_format='%.2f'); print(D.pivot(index='name',columns='market',values=['ret','fall']).loc[list(J)].round(1).to_string())
