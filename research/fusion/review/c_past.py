"""The past with the project's engine, own statistics: six order hours, blocks, years, trades, starts, lengths, parts"""
import sys,itertools; sys.path.insert(0,'/home/user/mint/research/fusion')
from past4 import *
pd.set_option('display.width',240,'display.max_columns',40,'display.max_rows',200)
F_={'X0':dict(G=0.),'X1':{},'L5':dict(looks=L5),'NS':dict(NS=1.),'rest':dict(rest=5),'L5+NS':dict(looks=L5,NS=1.),'D2':dict(looks=L5,NS=1.,rest=5)}
for l in L5: F_[f'only{l}']=dict(looks=(l,),NS=1.,rest=5); F_[f'x1only{l}']=dict(looks=(l,)); F_[f'no{l}']=dict(looks=tuple(q for q in L5 if q!=l),NS=1.,rest=5)
F_['look 10,15,20,25,30']=dict(looks=(10,15,20,25,30),NS=1.,rest=5); F_['look 30..50']=dict(looks=(30,35,40,45,50),NS=1.,rest=5); F_['look 20,30,40']=dict(looks=(20,30,40),NS=1.,rest=5); F_['look 10..90']=dict(looks=(10,20,30,60,90),NS=1.,rest=5)
R=[]; H=[]
for s in range(6): M=world(s); c={}; q={k:account(M,X,v,c) for k,v in F_.items()}; R.append({k:v[0] for k,v in q.items()}); H.append({k:v[2]['hold'] for k,v in q.items()})
ir=REAL.ir
def esw(x,y,on): z,u=eq(x[on],y[on],ir[on]); return cagr(x[on])-cagr(z)
T=[]
for a in('2015-10-01','2020-01-01'):
    on=win(a)
    for k in F_: T.append(dict(start=a[:4],form=k,ret=np.mean([cagr(r[k][on]) for r in R]),fall=np.mean([fall(r[k][on]) for r in R]),vX1=np.mean([esw(r[k],r['X1'],on) for r in R]),vX0=np.mean([esw(r[k],r['X0'],on) for r in R]),lo=min(esw(r[k],r['X1'],on) for r in R),hi=max(esw(r[k],r['X1'],on) for r in R)))
T=pd.DataFrame(T); T.to_csv('past_parts.csv',index=False,float_format='%.3f'); print(T.round(2).to_string())
print('BLOCK ERRORS of the mean of six hours (D2 less X1/X0, equal swing)')
def mean6(k,b,on,ix=None):
    o=[]
    for r in R:
        x,y,c=r[k][on],r[b][on],ir[on]
        z=eq(x,y,c)[0]
        o.append(cagr(x[ix])-cagr(z[ix]) if ix is not None else cagr(x)-cagr(z))
    return np.mean(o,0)
def blocks(n,B,L,seed):
    g=np.random.default_rng(seed); k=int(np.ceil(n/L)); s=g.integers(0,n,(B,k)); return ((s[:,:,None]+np.arange(L)).reshape(B,-1)[:,:n])%n
for a in('2015-10-01','2020-01-01'):
    on=win(a); n=on.sum()
    for b in('X1','X0'):
        for L in(20,91,180): v=mean6('D2',b,on,blocks(n,1000,L,L)); print(a[:4],b,'block',L,'point',round(float(mean6('D2',b,on)),2),'se',round(v.std(),2),'90%',np.quantile(v,[.05,.95]).round(2),'share<=0',(v<=0).mean())
on=win('2015-10-01'); yr=RD.year.values
# yearly parts of the log difference at equal swing (scale from the whole window)
W=[]; dl=[]
for r in R: x,y=r['D2'],r['X1']; u=(x-ir)[on].std()/(y-ir)[on].std(); dl.append(np.log1p(x)-np.log1p(scaled(y,ir,u)))
dl=100*np.mean(dl,0)*on; ny=on.sum()/365; print('by year, points of log gain:',{int(y):round(float(dl[yr==y].sum()),2) for y in np.unique(yr[on])},'sum',round(dl.sum(),2),'a year',round(dl.sum()/ny,2))
mo=pd.Series(dl,RD).resample('MS').sum(); top=mo.sort_values(ascending=False); print('best months',top[:6].round(2).to_dict(),'worst',top[-4:].round(2).to_dict()); print('a year without the best 1,2,3,5 months',[round((mo.sum()-top[:k].sum())/ny,2) for k in(1,2,3,5)],'months above 0',round((mo[mo!=0]>0).mean(),2))
print('leave one year out, equal swing remade, D2 less X1:',{int(y):round(float(np.mean([esw(r['D2'],r['X1'],on&(yr!=y)) for r in R])),2) for y in np.unique(yr[on])})
on20=win('2020-01-01'); print(' same since 2020:',{int(y):round(float(np.mean([esw(r['D2'],r['X1'],on20&(yr!=y)) for r in R])),2) for y in np.unique(yr[on20])})
# trades: spells with any holding in X0 at hour shift 0
h=H[0]['X0']; d=np.diff(np.r_[0,((h>.001)&on).astype(int),0]); sp=[(i,j,dl[i:j].sum()) for i,j in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1))]; sp.sort(key=lambda e:-e[2]); print('spells',len(sp),'best',[(str(RD[i])[:10],str(RD[min(j,len(RD)-1)])[:10],round(float(g),2)) for i,j,g in sp[:5]],'worst',[(str(RD[i])[:10],round(float(g),2)) for i,j,g in sp[-4:]]); print('a year without best 1,2,3 spells',[round((dl.sum()-sum(e[2] for e in sp[:k]))/ny,2) for k in(1,2,3)])
S=[]
for s0 in pd.date_range('2015-10-01','2022-12-01',freq='MS'):
    o=win(s0); S.append(dict(start=str(s0)[:7],**{f'{b}_{n}':v for b in('X1','X0') for n,v in(('sw',np.mean([esw(r['D2'],r[b],o) for r in R])),)},fallX1=np.mean([cagr(r['D2'][o])-same_fall(r['X1'][o],ir[o],fall(r['D2'][o])) for r in R]),fallX0=np.mean([cagr(r['D2'][o])-same_fall(r['X0'][o],ir[o],fall(r['D2'][o])) for r in R]),raw=np.mean([cagr(r['D2'][o])-cagr(r['X1'][o]) for r in R]),dfall=np.mean([fall(r['D2'][o])-fall(r['X1'][o]) for r in R])))
S=pd.DataFrame(S); S.to_csv('starts.csv',index=False,float_format='%.3f'); print(len(S),'starts; share above 0',(S.iloc[:,1:]>0).mean().round(2).to_dict()); print(S.describe().loc[['min','25%','50%','75%','max']].round(2).to_string()); print(S.iloc[::6].round(2).to_string())
print('days with crash rest on the past:',[int((REAL.kd<-.01).sum())],'dates',[str(x)[:10] for x in RD[REAL.kd<-.01]]); print('crash rest changes past return by',np.abs(R[0]['D2']-R[0]['L5+NS']).max())
