"""Shadow clones: noise = 126-day blocks of real development incomes (own averages before and after their break removed), all incomes cut on the same dates, so tails, serial links and family links stay. 5 years of history, 20 years live."""
from rules import *
D=load('dev');D=[x for x in D if x['fam']!='coin signals']
for x in D: x['label']=label(x)
C={}
for x in D:
    z=x['z'].copy();t=x['label']['tau'] if x['label']['kind']=='dead' else len(z);z[:t]-=z[:t].mean()
    if t<len(z): z[t:]-=z[t:].mean()
    C[x['name']]=pd.Series(z,x['day'])
N=pd.DataFrame(C)['1985-01-01':'2025-06-30'];N=N[N.notna().mean(axis=1)>.8];N=N.loc[:,N.notna().mean()>.85].fillna(0);famN=[next(x['fam'] for x in D if x['name']==c) for c in N.columns];V=N.values;V=V/V.std(0);print('noise panel',V.shape,'mean link inside family',round(np.mean([np.corrcoef(V[:,[i for i,g in enumerate(famN) if g==f]].T)[np.triu_indices(famN.count(f),1)].mean() for f in set(famN) if famN.count(f)>1]),2))
A=252;H=5*A;T=25*A;days=pd.bdate_range('2000-01-03',periods=T)
def world(kind,seed):
    R=np.random.default_rng(seed);st=R.integers(0,len(V)-126,T//126+1);e=np.concatenate([V[s:s+126] for s in st])[:T].copy();n=e.shape[1];S=np.clip(R.normal(1,.4,n),.4,2);die=(H+R.uniform(3,12,n)*A).astype(int);mu=np.tile(S,(T,1));tt=np.arange(T)[:,None]
    if kind=='steady': die[:]=T
    if kind=='half die': die=np.where(R.random(n)<.5,die,T)
    if kind in('dying','half die'): mu=np.where(tt>=die,-.3,mu)
    if kind=='reversing': mu=np.where(tt>=die,-S,mu)
    if kind=='slowly fading': mu=S-(S+.3)*np.clip((tt-die)/(8*A),0,1)
    if kind=='crash and recovery':
        for i in range(n): e[die[i]:die[i]+60,i]-=1.5*np.sqrt(A)/60
        die[:]=T
    if kind=='cost shock': die[:]=H+int(6*A);mu=np.where(tt>=die,S-1.5,mu)
    if kind=='all linked, die together': c=e.mean(1);e=.9*(c/c.std())[:,None]+.44*e;die[:]=H+int(6*A);mu=np.where(tt>=die,-.3,mu)
    if kind=='false signal': die[:]=H;mu=np.where(tt>=H,-.2,1.)*np.ones((1,n))
    if kind=='no signal': die[:]=H;mu=np.zeros((T,n))
    z=e+mu/np.sqrt(A);L=[]
    for i in range(n): L.append(dict(name=f'{i}',fam=famN[i],z=z[:,i],day=days,sd=np.full(T,.005),A=A,adm=H,kz=np.full(T,.3),known={},true=mu[:,i]/np.sqrt(A),die=int(die[i])))    # opening cost .3 daily swings, as .15% on an income swinging 8% a year
    return L
@njit(cache=True)
def two(z,s,d,rate):      # exact filter that is told the income's true level alive (s) and dead (d): the best possible decision
    n=len(z);w=np.ones(n);p=1.
    for t in range(n):
        p=p*(1-rate);a=p*np.exp(z[t]*s-.5*s*s);b=(1-p)*np.exp(z[t]*d-.5*d*d);p=a/(a+b);w[t]=1. if p*s+(1-p)*d>0 else 0.
    return w
def best(L): return [shift2(two(x['z'],x['true'][0],min(x['true'][-1],-.02),1/(12*x['A'])),1.) for x in L]
RU={'told levels, best stop':best,'filter':lambda L:[band(x,post(x)[0]) for x in L],'SHARE by filter':lambda L:share(L,[shift2(post(x)[0],.5) for x in L]),'SHARE by 3 years':lambda L:share(L,[srmean(x,3) for x in L]),'fall 3 back':lambda L:[fall(x,3) for x in L],'fall 1 back':lambda L:[fall(x,1) for x in L],'CUSUM 3 back':lambda L:[cusum(x,3) for x in L],'last 3 years':lambda L:[ndays(x,3) for x in L],'BAYES 50':lambda L:[bayes(x,.5) for x in L],'BAYES 95':lambda L:[bayes(x) for x in L],'HOLD':lambda L:[hold(x) for x in L],'knows the truth':lambda L:[(x['true']>0).astype(float) for x in L]}
if __name__=='__main__':
    O={}
    for k in ('steady','half die','dying','reversing','slowly fading','crash and recovery','cost shock','all linked, die together','false signal','no signal'):
        acc={r:[] for r in RU}
        for sd in range(6):
            L=world(k,100+sd)
            for r,f in RU.items():
                for x,w in zip(L,f(L)):
                    a=H;y=10/np.sqrt(A)*(w*x['true']-np.abs(np.diff(w,prepend=w[:1]))*x['kz']);h=10/np.sqrt(A)*x['true'];d=x['die'];off=np.flatnonzero(w[d:]<.5) if d<T else []       # money by TRUE averages: no luck in the score
                    acc[r].append((y[a:].mean()*A,h[a:].mean()*A,np.minimum(w[a:d],1).mean() if d>a else np.nan,(off[0]/21 if len(off) else (T-d)/21) if d<T else np.nan,(np.abs(np.diff((w[a:d]>=.5).astype(int)))==1).sum()/2/max((d-a)/A,.1) if d>a else np.nan))
        O[k]={}
        for r in RU:
            q=np.array(acc[r]);O[k][r]=dict(points=round(q[:,0].mean(),2),less_hold=round((q[:,0]-q[:,1]).mean(),2),in_market_while_alive=round(float(np.nanmean(q[:,2])),2) if np.isfinite(q[:,2]).any() else None,delay_months=round(float(np.nanmedian(q[:,3])),0) if np.isfinite(q[:,3]).any() else None,false_stops_a_year=round(float(np.nanmean(q[:,4])),2) if np.isfinite(q[:,4]).any() else None)
        print(k,'| rule: points, less hold, in market while alive, delay months, false stops a year');[print(f'   {r:24s}',*[('-' if v is None else round(float(v),2)) for v in O[k][r].values()]) for r in RU]
    json.dump(O,open('out/worlds.json','w'),indent=1,default=float)
