"""How good must a forecast be on MINT's own trades? Same trades as mint_val.py, 60 draws a cell instead of 12, drop-a-third against a gentle tilt; error of a link measured on MINT's trades."""
import os,json,sys
os.chdir('/home/user/w/r/research/grand3/macro/code');sys.path.insert(0,'.');sys.dont_write_bytecode=True
src=open('mint_val.py').read().split("from scipy.stats import norm as nn")[0];exec(src);from scipy.stats import norm as nn;O={};g=np.random.default_rng(77)
tilt=lambda z:np.where(rk(z)<=1/3,.75,np.where(rk(z)>2/3,1.25,1.))
for t in('direction','net','profit'):
    z=nn.ppf(np.clip(pd.Series(T[t]+1e-9*g.normal(size=len(T))).groupby(T.leg).rank(pct=True),.01,.99))
    # one draw per Bitcoin spell shared by the four clocks: noise that is alike when trades overlap
    for lab,f in(('drop a third (theirs)',dec),('tilt .75 / 1.25',tilt)):
        r={}
        for rho in(0,.05,.1,.2,.3): v=[score(run(f(rho*z+(1-rho**2)**.5*g.normal(size=len(z)))))[0] for _ in range(60)];r[rho]=[round(float(np.mean(v)),2),round(float(np.std(v)/60**.5),2),round(float(np.std(v)),2)]
        O[f'{t}, {lab}: points at link 0,.05,.1,.2,.3 (mean, error, spread of one history)']=r;print(t,lab,r,flush=True)
b=T[T.leg=='b'];ov=b.sort_values('a');grp=(ov.a>ov.b.cummax().shift(1)).cumsum();O['Bitcoin trades; separate spells after joining overlaps; months touched']=[len(b),int(grp.nunique()),int(pd.to_datetime(b.day).dt.to_period('M').nunique())]
n=O['Bitcoin trades; separate spells after joining overlaps; months touched'][1];O['error of a link on Bitcoin trades, from the spells']=round(1/n**.5,3)
c=np.array([float((sum(SS_[r.leg].fillna(0) for SS_ in []) if False else 0)) for r in b.itertuples()]) if False else None
print(O);json.dump(O,open('/home/user/w/r/research/grand3/review/minds/out/need.json','w'),indent=1)
