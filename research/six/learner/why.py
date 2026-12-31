"""after the exam: where does the gain on other markets come from? Explains only, passes nothing."""
from markets import *; import warnings; warnings.filterwarnings('ignore'); T=pd.Timestamp; a,b=T('2010'),T('2025-07-01'); par={m:i%2 for i,m in enumerate(sorted(Y))}; keep=lambda m: par[m]==1; N=['F','C','H','S','O']
O=play(Y,['A','C','P'])
def pr(T_,lab): show(T_,lab,1)
print('kinds',pd.Series({m:K[m] for m in Y if keep(m)}).value_counts().to_dict())
def err(z): return f'{z.mean():+.2f} ({z.std()/len(z)**.5:.2f})'
print('\n1. leave one share out (its money to F at the start), form A')
import mix
for j in range(1,5):
    st=START.copy(); st[0]+=st[j]; st[j]=0; R={}
    for m,x in Y.items():
        if keep(m): X=np.maximum(np.nan_to_num(x[N].values),-.95); r,H,low=mix.run(X,st,0.,0.,KCUSH,COST,Z,False); R[m]=(x.index,X,{'without '+N[j]:(r,H,H[:,0],low)})
    pr(score(R,keep,a,b,252,'Y'),'all exam')
print('\n2. where the money sits at the end, mean over exam markets'); 
for f in 'ACP':
    for kd in('share','other'): print(f,kd,dict(zip(N,np.mean([O[m][2][f][1][-1] for m in O if keep(m) and (K[m]=='share')==(kd=='share')],0).round(3))))
print('\n3. placebo: every market gets the mean weights of all markets of its kind that day (A), so nothing of its own is learnt')
W={}
for kd in(1,0): W[kd]=sum(pd.DataFrame(O[m][2]['A'][1],O[m][0]).reindex(pd.date_range('1986','2025-06-30')).ffill().fillna(0) for m in O if (K[m]=='share')==kd); W[kd]=W[kd].div(W[kd].sum(axis=1),axis=0)
R={}
for m in O:
    if keep(m): ix,X,r=O[m]; H=W[int(K[m]=='share')].reindex(ix).values; R[m]=(ix,X,{'A':r['A'],'placebo':((H*X).sum(1),H,H[:,0],1.)})
S=score(R,keep,a,b,252,'Y'); pr(S,'exam'); pr(S[S.m.map(K)=='share'],'shares'); pr(S[S.m.map(K)!='share'],'not shares'); q=S.pivot_table(index='q',columns='f',values='gain'); print('A less placebo',err(q.A-q.placebo)); 
print('\n4. by the later luck of plain holding (hindsight, exam years): gain of A'); g=S[S.f=='A'].groupby('m').gain.mean(); h=pd.Series({m:((O[m][1][O[m][0]>=a,2]-O[m][1][O[m][0]>=a,1]).mean()-(O[m][1][O[m][0]>=a,0]-O[m][1][O[m][0]>=a,1]).mean())*25200 for m in g.index}); print(g.groupby(pd.qcut(h,4)).agg(['mean','count']).round(2)); print('half holding beats the engine on',(h>0).mean().round(2),'of exam markets; shares',(h[[K[m]=='share' for m in h.index]]>0).mean().round(2))
S=score(O,keep,a,b,252,'Y'); q=S.pivot_table(index='q',columns='f',values='gain'); print('\n5. P less C, exam',err(q.P-q.C),'without shares',err((lambda z:z.P-z.C)(S[S.m.map(K)!='share'].pivot_table(index='q',columns='f',values='gain'))))
print('\n6. decay planted from 2015: F and S (half) and O get mean excess zero on every market')
Q={}
for m,x in Y.items():
    z=x.copy(); s=(z.index>=T('2015')).copy()
    if s.sum()<252*5: continue
    for c,kf in(('F',1),('O',1)): z.loc[s,c]-=(z[c]-z.C)[s].mean()
    z['S']=.5*z.F+.5*z.C; Q[m]=z
PQ=play(Q); 
for f in FORMS:
    k=np.array([np.interp([2015,2016,2018,2020,2023,2025.4],r[0].year+r[0].dayofyear/365,r[2][f][2]) for m,r in PQ.items() if keep(m)]); print(f,'money on the engine Jan 2015, 16, 18, 20, 23, mid 25',k.mean(0).round(2),'markets under half at the end',(k[:,-1]<.5).mean().round(2))
pr(score(PQ,keep,T('2015'),b,252,'Y'),'planted')
print('\n7. MINT, half and half, daily'); 
for f in ['A','B','C','BET']:
    for s0 in('2015-10-01','2020-01-01'):
        rb=play({'b':B},[f])['b']; rg=play({'g':G},[f])['g']; e=pd.concat([pd.DataFrame(dict(l=r[2][f][0],F=r[1][:,0],c=r[1][:,1],h=r[1]@START),r[0]) for r in(rb,rg)],axis=1,keys=['b','g']).loc[s0:]; e=e.fillna(0); z=.5*e.b+.5*e.g; F=z.F-z.c; x=z.l-z.c; hd=z.h-z.c; u=F.std()/x.std(); d=u*x-F; dh=u*x-hd*F.std()/hd.std(); by=lambda v: v.groupby(v.index.year).sum()*100; print(f,s0[:4],'gain equal swing',err(by(d)),'above held',err(by(dh)),'fall',round(100*dd(z.l.values),2),'frozen',round(100*dd(z.F.values),2),'return',round(100*365*np.log1p(z.l).mean(),1),round(100*365*np.log1p(z.F).mean(),1))
