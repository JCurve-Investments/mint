import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']; sys.dont_write_bytecode=True
import numpy as np,pandas as pd; from spec import *; import real
Gd=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); gr=(Gd.close.shift(-1)/Gd.close-1).fillna(0); W=real.gld(); gw,_=weights(W); gh=pd.Series(gw['E1'][:len(W['days'])],pd.DatetimeIndex(W['days']))
def k_of(h,r,gh,gr):
    ew=lambda x:pd.Series(x).ewm(halflife=20).mean().values; vb,vg,cv=[np.r_[np.nan,ew(x)[:-1]] for x in(r*r,gr*gr,r*gr)]; s=np.sqrt(np.maximum(.25*(h*h*vb+gh*gh*vg+2*h*gh*cv),0)); s=np.nan_to_num(s); on=s>1e-6
    past=pd.Series(np.where(on,s,np.nan)).expanding(60).mean().ffill().shift(1).values; k=np.where(on&(past==past),np.clip(past/np.maximum(s,1e-9),.75,1.),1.); o=np.ones(len(k)); z=1.
    for i in range(len(k)):
        if abs(k[i]-z)>.1: z=k[i]
        o[i]=z
    return o
def pair(q,coin):
    a=365. if coin else 252.; L=(20,25,30,35,40) if coin else (14,17,21,24,28); p=q.values; v=np.fmax(np.nan_to_num(evol(p),nan=1),1e-5); m=mean(p,200 if coin else 138); lo=np.where(m==m,np.where(p<m,1,2),0); w0=np.minimum((.4 if coin else .12)/(v*a**.5),1.)
    h=np.mean([book(p,soft(mv(p,v,l)),w0,lo,.15) for l in L],0); h=np.r_[0,h[:-1]]; r=np.r_[p[1:]/p[:-1]-1,0]; g=gh.reindex(q.index).ffill().fillna(0).values; x=gr.reindex(q.index).fillna(0).values; k=k_of(h,r,g,x); c=.0015 if coin else .0005
    acc=lambda H,GH:.5*(H*r-np.abs(np.diff(H,prepend=0))*c)+.5*(GH*x-np.abs(np.diff(GH,prepend=0))*.0005); return acc(h,g),acc(h*k,g*k),a,k
O={'coins':{},'others':{}}; kk=[]
d=pd.read_pickle('/tmp/bk/um/d.pkl').astype(float)[:'2025-06-29']; bad=('BTC','USDC','BUSD','TUSD','DEFI','PAXG','XAU','EUR','FOOTBALL','BLUEBIRD')
for s in d:
    q=d[s].dropna()
    if s.startswith(bad) or len(q)<730: continue
    a,b,y,k=pair(q,True); O['coins'][s]=(pd.Series(a,q.index)['2020-07':],pd.Series(b,q.index)['2020-07':],y); kk.append((k<1).mean())
y=real.panel(); D={m:g.drop_duplicates('date').set_index('date').c.dropna() for m,g in y.groupby('m')}; use=[m for m in D if (m.endswith('=F') or m.endswith('=X') or m.startswith('^')) and m not in('GC=F','MGC=F','^VIX','^TNX','^IRX','^FVX','^TYX','^GVZ','^OVX','BTC=F','ETH=F')]
for m in use:
    q=D[m]['2004-11-18':]; q=q[q>0]
    if len(q)<1500: continue
    a,b,y_,k=pair(q,False); O['others'][m]=(pd.Series(a,q.index)['2006':],pd.Series(b,q.index)['2006':],y_)
print({g:len(x) for g,x in O.items()},'others:',sorted(O['others']))
def pooled(X,dem):
    Z={}
    for m,(a,b,y) in X.items():
        if a.std()==0: continue
        if dem: a=a-a.mean(); b=b-b.mean()
        f=13./(100*a.std()*y**.5); Z[m]=(b*a.std()/b.std()-a)*f*y*100
    Z=pd.DataFrame(Z); return Z
def est(Z):
    s=Z.sum(axis=1); c=Z.notna().sum(axis=1); q=(Z.index-Z.index[0]).days//91; S,C=s.groupby(q).sum().values,c.groupby(q).sum().values; g=np.random.default_rng(0); b=[]
    for _ in range(4000): i=g.integers(0,len(S),len(S)); b.append(S[i].sum()/C[i].sum())
    return S.sum()/C.sum(),np.std(b)
R={}
for g,X in O.items(): R[g]=est(pooled(X,True))[1]; print('BLIND error',g,round(R[g],2))
print('BLIND error, both equal weight',round((R['coins']**2+R['others']**2)**.5/2,2))
if len(sys.argv)>1:
    T={g:est(pooled(X,False)) for g,X in O.items()}
    for g in T: Z=pooled(O[g],False); print(g,'gain %+.2f (%.2f)'%T[g],'markets above zero %.0f%%'%(100*(Z.mean()>0).mean()),'halves',[round(float(np.nanmean(Z.iloc[i].values)),2) for i in(slice(0,len(Z)//2),slice(len(Z)//2,None))])
    print('both %+.2f (%.2f)'%(.5*(T['coins'][0]+T['others'][0]),(T['coins'][1]**2+T['others'][1]**2)**.5/2))
    P=real.btc(); q=pd.Series(P['p'][:-1][::4],pd.DatetimeIndex(P['days'])); a,b,y_,k=pair(q,True); print('Bitcoin itself since Oct 2015 %+.2f (%.2f)'%est(pooled({'b':(pd.Series(a,q.index)['2015-10':],pd.Series(b,q.index)['2015-10':],y_)},False)),'size cut on %.0f%% of days'%(100*(k<1).mean()))
