"""VV-FLOW and MAG: a forecast that removes a share x of the squared error of the swing forecast: u = x*err + sqrt(x(1-x))*noise with the error's own persistence. Bitcoin, MINT's kind of sizing."""
from common_b import *
P=btc()["2015-01-01":]; r=P.pct_change().fillna(0); lv=np.log(r.ewm(halflife=20,min_periods=20).std()); fut=np.log(np.sqrt((r**2).rolling(5).mean().shift(-5))); err=(fut-lv); err=err-err.mean(); on=(P>P.shift(30)).astype(float); best=pd.read_parquet(f"{RAW}/t3/best.parquet").best.dropna(); u0=np.exp(lv).expanding(60).median()
def acc(q,cost=.001):
    h=(on*(.8*u0/np.exp(q)).clip(upper=1)).shift(1).fillna(0); return h*r-h.diff().abs().fillna(0)*cost
g=lambda Z:36500*(Z[:,1].mean()/Z[:,1].std()*Z[:,0].std()-Z[:,0].mean()); o=acc(lv); rg=np.random.default_rng(1); sd=err.std(); E=err.fillna(0).values
print("spread of the error",round(sd,2),"own link at 5 days",round(err.autocorr(5),2))
for x in (.01,.02,.03,.035,.05,.10):
    G=[];S=[]
    for k in range(24):
        n=rg.normal(size=len(P)+4); n=np.convolve(n,np.ones(5)/5**.5,"valid")*sd; q=lv+x*E+np.sqrt(x*(1-x))*n; d=(acc(q)-o).reindex(best.index).fillna(0); Z=np.c_[best.values,(best+.5*d).values]; G.append(g(Z)); 
        if k<4: S.append(boot(g,Z,91,300).std())
    print(f"  removes {x:.1%} of squared error: {np.mean(G):+.3f} points (time error {np.mean(S):.3f}), upper {np.mean(G)+1.645*np.mean(S):+.3f}",flush=True)
# exposures: how often does the size cap bind
h=(.8*u0/np.exp(lv)).clip(upper=1); print("days at the cap",round((h>=1).mean(),2))
