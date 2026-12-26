import sys;sys.path.insert(0,'/home/user/w/r/research/grand3/review/crash')
from stats import *
import json,warnings;warnings.filterwarnings('ignore')
R3='/home/user/w/run/r3/crash/';O={}
def pool(f,sets='cd',fn=None):
    return sum(daily(r,x=fn(r) if fn else None) for k in sets for r in [fills(k,f)])/len(sets)
def epis(s,gap=3):
    z=s[s.abs().values>0].index if isinstance(s,pd.Series) else s;return np.cumsum(np.r_[True,np.diff(z)>np.timedelta64(gap,'D')]),z
rng=np.random.default_rng(7)
print('== 1 episodes (fill days up to 3 days apart joined), own rebuild')
S={(k,f):daily(fills(k,f)) for k in 'cd' for f in('base','C','base1','A','C8','C16','C1','rnd','late')}
for lab,sets in(('pool','cd'),('c','c'),('d','d')):
    A=sum(S[k,'C'] for k in sets)/len(sets);B=sum(S[k,'base'] for k in sets)/len(sets);use=(A!=0)|(B!=0);g,ix=epis(A.index[use])
    for n,x in(('C',A),('base',B),('C-base',A-B)):
        e=x[use].groupby(g).sum().values;N=len(e);t=e.mean()/e.std(ddof=1)*N**.5;sg=rng.choice([-1,1],(200000 if lab=='pool' else 50000,N));p=((sg*e).sum(1)>=e.sum()).mean();bt=100*rng.choice(e,(20000,N)).sum(1)/Y;so=np.sort(e)[::-1];L={q:round(100*so[q:].sum()/Y,2) for q in(1,3,5,10)}
        tq=[so[q:].mean()/so[q:].std(ddof=1)*(N-q)**.5 for q in(5,)];yr={int(a):round(100*b,2) for a,b in x.groupby(x.index.year).sum().items()}
        # calendar order of the test: positive share
        O[f'ep {lab} {n}']=dict(N=N,pts=100*e.sum()/Y,t=t,p=p,ci=np.percentile(bt,[2.5,97.5]).tolist(),without=L,years=yr);print(f'{lab:5s}{n:7s} episodes {N} up {np.mean(e>0):.2f} pts {100*e.sum()/Y:.2f} t {t:.2f} sign-flip p {p:.5f} boot 95% {np.percentile(bt,2.5):.2f}..{np.percentile(bt,97.5):.2f} without best 1,3,5,10 {L} (t without 5: {tq[0]:.1f}) {yr}')
A=pool('C')-pool('base');use=A!=0;g,ix=epis(A.index[use]);top=A[use].groupby(g).agg(['sum','size']);top['from']=[ix[g==q][0].date() for q in top.index];print(top.nlargest(6,'sum'))
print('== 2 money limit, from the fills themselves')
for k in 'cd':
    for f in('base','C'):
        r=fills(k,f);m=0;c=0
        for l,q in r.groupby('leg'):
            ev=pd.concat([pd.Series(q.w.values,index=q.t.values),pd.Series(-q.w.values,index=q.tx.values+1)]).groupby(level=0).sum().sort_index().cumsum();m+=ev.max()
        q=r.copy();dup=0
        q=q.sort_values(['leg','sym','t']);dup=int(((q.t<=q.tx.shift())&(q.sym==q.sym.shift())&(q.leg==q.leg.shift())).sum());print(k,f,'highest use with exit minute counted',round(100*m,3),'% ; same coin twice',dup,'most fills in one minute',r.groupby('t').size().max())
h=[]
for k in 'cd':
    b=pd.read_parquet(W+f'theirs_{k}.parquet').query("form=='C'").sort_values(['leg','sym','t']);h.append((k,int(((b.t<b.t.shift()+b.J.shift())&(b.sym==b.sym.shift())&(b.leg==b.leg.shift())).sum()),len(b)))
print('team list: new fill in a coin still held in the same leg',h)
print('== 3 exposure')
def expo(k,f): r=fills(k,f);return (r.w*(r.tx-r.t)).sum()/(Y*525960),r.w.sum()/Y
def low(k,f):
    """worst fall of the account at closes, all positions of a month on one line (uses lowest close of each, an upper bound)"""
    r=fills(k,f);return (r.w*r.low.clip(upper=0)).groupby(r.date).sum().min()
X={}
for f in('base','A','base1','C8','C16','C','C1','rnd','late'):
    e=[expo(k,f) for k in 'cd'];p,se,t=t2(sum(S[k,f] for k in 'cd')/2);mm=np.mean([a for a,b in e]);to=np.mean([b for a,b in e]);lo=np.mean([low(k,f) for k in 'cd']);X[f]=(p,mm,to,lo);print(f"{f:6s} pts {p:.2f} ({se:.2f}) average money at work {100*mm:.4f}% turnover a year {to:.2f} worst day of lows {100*lo:.2f}% | net per turnover {p/to:.2f}% per average money {p/(100*mm):.0f}",'c',round(t2(S['c',f])[0],2),'d',round(t2(S['d',f])[0],2))
C=sum(S[k,'C'] for k in 'cd')/2
for lab,kk in(('same turnover',2),('same money x time',1),('same sum of lows',3)):
    for b in('base','A'):
        q=X['C'][kk]/X[b][kk];s=C-q*sum(S[k,b] for k in 'cd')/2;print(f'C less {b} scaled x{q:.2f} ({lab}):',[round(v,2) for v in t2(s)]);O[f'C less {b} {lab}']=[q,*t2(s)]
s=C-sum(S[k,'base1'] for k in 'cd')/2;print('C less base at 1% an order',[round(v,2) for v in t2(s)]);O['C-base1']=t2(s)
s=C-sum(S[k,'A'] for k in 'cd')/2;print('C less A',[round(v,2) for v in t2(s)]);O['C-A']=t2(s)
s=sum(S[k,'C1'] for k in 'cd')/2-sum(S[k,'base1'] for k in 'cd')/2;print('C at 1% less base at 1%',[round(v,2) for v in t2(s)])
print('late (all data one more minute old)',[round(v,2) for v in t2(sum(S[k,'late'] for k in 'cd')/2)])
print('== 4 how fresh: C fills in c/d that sit on the same coin within 10 minutes of a touched order in the spent sets')
E={k:pd.read_parquet(R3+f'ev2/{k}_0.08.parquet',columns=['sym','ts']) for k in 'boa'};T={}
for k,e in E.items():
    for s,g in e.groupby('sym'): T.setdefault(s.replace('1000',''),[]).append(g.ts.values//60000)
T={s:np.sort(np.concatenate(v)) for s,v in T.items()};days=set(np.concatenate([e.ts.values//86400000 for e in E.values()]))
def seen(s,t,h=10):
    s=s.replace('USD_PERP','USDT').replace('1000','')
    if s not in T: return False
    a=T[s];i=np.searchsorted(a,t);return bool((i<len(a) and a[i]-t<=h) or (i>0 and t-a[i-1]<=h))
Z={}
for k in 'cd':
    for f in('C','base'):
        r=fills(k,f).copy();r['seen']=[seen(s,t) for s,t in zip(r.sym,r.t)];Z[k,f]=r;d=r.t//1440;print(k,f,'same coin same moment already spent',round(r.seen.mean(),3),'share of income',round((r.w*r.net)[r.seen].sum()/(r.w*r.net).sum(),3),'| crash day spent',round(np.mean([x in days for x in d]),3),'| net seen',round(100*r.net[r.seen].mean(),2),'unseen',round(100*r.net[~r.seen].mean(),2),'n',int((~r.seen).sum()))
u=[(daily(Z[k,'C'][~Z[k,'C'].seen]),daily(Z[k,'base'][~Z[k,'base'].seen])) for k in 'cd'];print('only unseen, C',t2((u[0][0]+u[1][0])/2),'base',t2((u[0][1]+u[1][1])/2),'diff',t2((u[0][0]+u[1][0]-u[0][1]-u[1][1])/2));print('  set c alone, unseen diff',t2(u[0][0]-u[0][1]))
a=pd.read_csv('/home/user/w/r/research/grand3/crash/out/daily_bo.csv',index_col=0,parse_dates=True).reindex(IX).fillna(0);sp=(a['b_C']+a['o_C']-a['b_base']-a['o_base'])/2;fr=C-pool('base');use=(sp!=0)|(fr!=0);g,ix=epis(sp.index[use]);x,y=sp[use].groupby(g).sum(),fr[use].groupby(g).sum();print('link of C-base by episode, spent against fresh',round(np.corrcoef(x,y)[0,1],2),'rank',round(stats.spearmanr(x,y)[0],2),'spent in same span',t2(sp));O['corr']=float(np.corrcoef(x,y)[0,1])
b,a0=np.polyfit(x,y,1);res=y-b*x;print('fresh diff left after what the spent diff explains: intercept a year',round(100*a0*len(x)/Y,2),'t',round(a0/(res.std(ddof=2)*np.sqrt(1/len(x)+x.mean()**2/((x-x.mean())**2).sum())),2),'slope',round(b,2))
print('== 5 coin size, order size')
for k in 'cd':
    r=fills(k,'C');r=r.assign(q=pd.qcut(r.vol24,3,labels=['small','mid','large']));print(k,'by dollar volume of the last day',r.groupby('q').agg(n=('net','size'),net=('net',lambda v:round(100*v.mean(),2)),vol=('vol24','median')).to_dict('index'),'points',{q:round(100*(g.w*g.net).sum()/Y,2) for q,g in r.groupby('q')})
    lim=r.ref*(1-r.depth);frac=((lim-r.flow)/(r.fhigh-r.flow)).clip(0,1);below=r.usd*frac
    for acc in(1e4,1e5,1e6,5e6):
        o=r.w*acc;row=[]
        for part in(.1,.25): fl=np.minimum(1,part*below/o);row.append(f'{100*(r.w*fl*r.net).sum()/Y:.2f} (filled {fl.mean():.2f})')
        # exit: sale no more than 10% of the exit is checked by volume at entry minute only
        print(k,f'account ${acc:,.0f} order ${.005*acc:,.0f}: points if we get at most 10%, 25% of the dollars traded below our price in that minute',row,'| median dollars below',round(below.median()))
print('== 6 errors, single coins, dead coins')
for k in 'cd':
    r=fills(k,'C');tot=(r.w*r.net).sum();s=(r.w*r.net).groupby(r.sym).sum().sort_values(ascending=False);dp=(r.flow/r.limit-1);print(k,'top coins share',(s.head(5)/tot).round(3).to_dict(),'| fills lowest over 25% through the order',int((dp<-.25).sum()),'income share',round((r.w*r.net)[dp<-.25].sum()/tot,3),'| minute volume under $1,000:',int((r.usd<1000).sum()),round((r.w*r.net)[r.usd<1000].sum()/tot,3),'| gains cut at 10%',round(100*(r.w*r.net.clip(upper=.10)).sum()/Y,2),'| worst 5',(100*r.net.nsmallest(5)).round(1).tolist())
    print('   exit at the low of the exit minute',round(100*(r.w*(r.xlow/r.e-1-r.cost)).sum()/Y,2),'at its close',round(100*(r.w*(r.xclose/r.e-1-r.cost)).sum()/Y,2),'| small account fees .40/.60 (no extra spread cut)',round(100*(r.w*(r.net+r.cost-np.where(r.taker>0,.006,.004)-.0075)).sum()/Y,2))
json.dump(O,open('/home/user/w/r/research/grand3/review/crash/attack.json','w'),indent=1,default=float)
