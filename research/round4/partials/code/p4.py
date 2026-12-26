"""Topic 4: moving the money between two trend books. Fixed equal money against six moving schemes."""
from com import *; from p2b import markets,hold,ret; from math import erf
SC=['IR','RS','FB','CO','BE','FR']
def weights(R,ppy,cd):
    """R: two columns of daily returns of the two books (each on its own money, above T-bills). Decided every 21/30 days from days before. Returns dict scheme -> weight of book one in force"""
    n=len(R); st=30 if cd else 21; L=ppy; W={k:np.full(n,.5) for k in SC}; V=R.values if hasattr(R,'values') else R; c1=np.cumsum(np.vstack([[0,0],V]),0); c2=np.cumsum(np.vstack([[0,0],V**2]),0); cx=np.r_[0,np.cumsum(V[:,0]*V[:,1])]; e=np.cumprod(1+V,0); dd=1-e/np.maximum.accumulate(np.maximum(e,1.),0)
    for i in range(L,n,st):                                       # weight in force from day i+1 (one day later)
        a=lambda k,d:(c1[i+1]-c1[max(i+1-k,0)])/min(k,i+1); s=lambda k:np.sqrt(np.maximum((c2[i+1]-c2[max(i+1-k,0)])/min(k,i+1),1e-12)); z=slice(i+1,min(i+1+st,n)); s60=np.maximum(s(int(60*ppy/365) if not cd else 60),.15*s(L)); sl=s(L); sa=s(i+1)
        W['IR'][z]=(1/s60[0])/(1/s60).sum(); W['FR'][z]=(1/sa[0])/(1/sa).sum(); y=a(L,0)/np.maximum(sl,1e-9); W['RS'][z]=.75 if y[0]>y[1] else (.25 if y[1]>y[0] else .5)
        f=np.maximum(.25,1-5*dd[i]*.142/ppy**.5/np.maximum(sa,1e-9)); W['FB'][z]=f[0]/f.sum()
        cv=(cx[i+1]-cx[i+1-L])/L-a(L,0)[0]*a(L,0)[1]; v=sl**2; W['CO'][z]=np.clip((v[1]-cv)/max(v[0]+v[1]-2*cv,1e-12),.1,.9)
        T=(i+1)/ppy; sh=a(i+1,0)/np.maximum(sa,1e-9)*ppy**.5; b=(sh*T+.5/.35**2)/(T+1/.35**2); b=.5*b+.5*b.mean(); b=np.maximum(b,.05); q=b/sa; W['BE'][z]=np.clip(q[0]/q.sum(),.2,.8)
    return W
def acct(V,w,k): g=w*V[:,0]+(1-w)*V[:,1]; return g-np.abs(np.diff(w,prepend=w[0]))*k
sh=lambda x,p:x.mean()/x.std()*p**.5
def books():
    """trend books above T-bills: bench markets, least-used coins and shares, each scaled to nothing (own money)"""
    P={k:v for k,v in panel().items() if k not in('y_^VIX','y_^IRX')}|markets(); tb=pd.read_csv('/tmp/e8/raw/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; O={}
    for k,(s,ppy,kind) in P.items():
        kd='coin' if kind=='coin' else 'share'; p=s.values.astype(float); r=ret(p,hold(p,ppy,kd),kd); st=30 if kd=='coin' else 140
        if kind=='share' or k[0]=='n' or k[0]=='f' or (k[:2]=='y_' and '=' not in k): i=(pd.to_numeric(tb,errors='coerce').ffill().reindex(s.index,method='ffill').fillna(0)/100/ppy).values; w=np.r_[0,0,hold(p,ppy,kd)][:len(p)]; r=r-w*i      # shares and funds are bought with cash
        r=pd.Series(r,s.index)[st:]
        if len(r)>=3*ppy: O[k]=(r,'coin' if kd=='coin' else 'other')
    return O
def pairs(B,seed=1,each=(134,133,133)):
    g=np.random.default_rng(seed); C=[k for k in B if B[k][1]=='coin']; N=[k for k in B if B[k][1]=='other']; L=[]
    for t,n,(X,Y) in zip(('coin+other','other+other','coin+coin'),each,((C,N),(N,N),(C,C))):
        c=0; tries=0; seen=set()
        while c<n and tries<20000:
            tries+=1; a,b=g.choice(X),g.choice(Y)
            if a==b or (a,b) in seen or (b,a) in seen: continue
            F=pd.concat([B[a][0],B[b][0]],axis=1)
            F=F.fillna(0)[max(B[a][0].index[0],B[b][0].index[0]):min(B[a][0].index[-1],B[b][0].index[-1])] if t=='coin+other' else F.dropna()
            ppy=365 if t!='other+other' else 252
            if len(F)<4*ppy or F.iloc[:len(F)//2].corr().iloc[0,1]>.2 or (F.std()==0).any(): continue
            seen.add((a,b)); L.append((t,a,b,F,ppy)); c+=1
    return L
def judge(L,B=400,cost=1.):
    D={(s,b):{} for s in SC for b in('M50','FR')}; ty={}
    for j,(t,a,b,F,ppy) in enumerate(L):
        W=weights(F,ppy,t!='other+other'); V=F.values; k=.0015*cost if t=='coin+coin' else (.0010*cost if t=='coin+other' else .0005*cost); X={s:acct(V,W[s],k)[ppy:] for s in SC}; X['M50']=acct(V,np.full(len(V),.5),0)[ppy:]; ty[j]=t
        for s in SC:
            for b_ in('M50','FR'):
                if s!=b_: x,y=X[s],X[b_]; D[s,b_][j]=pd.Series((x/x.std()-y/y.std())*ppy**.5,F.index[ppy:])
    O={}
    for (s,b),d in D.items():
        if not d: continue
        o={}
        for t in('coin+other','other+other','coin+coin'):
            q=[j for j in d if ty[j]==t]
            if not q: continue
            G=pd.DataFrame({j:d[j] for j in q}); V=np.nan_to_num(G.values); N=G.notna().values.astype(float); m=G.mean(); z=[]
            for i in boot(len(G),B,91): c=N[i].sum(0); ok=c>200; z.append((V[i].sum(0)[ok]/c[ok]).mean())
            e=float(np.std(z)); g_=float(m.mean()); o[t]=dict(gain=g_,se=e,p=.5*(1-erf(g_/e/2**.5)),better=float((m>0).mean()),pairs=len(q))
        O[f'{s} against {b}']=o
    return O
def show4(O): print(pd.DataFrame({k:{t:f"{v['gain']:+.3f} ({v['se']:.3f}) {v['better']:.2f}" for t,v in o.items()} for k,o in O.items()}).T.to_string())
if __name__=="__main__":
    O={}
    # planted: Sharpe of each book wanders (half-life one year, spread 1) or stays
    g=np.random.default_rng(2)
    for nm,sp in(('nothing to learn',0.),('Sharpe wanders',1.)):
        L=[]; ix=pd.date_range('2005','2015',freq='D')
        for t in range(120):
            n=len(ix); z=np.zeros((n,2)); ph=.5**(1/365); q=g.standard_normal((n,2))*sp*(1-ph*ph)**.5; x=g.standard_normal(2)*sp
            for i in range(n): x=ph*x+q[i]; z[i]=x
            L.append(('coin+other','a','b',pd.DataFrame(((z+.5)/365**.5+g.standard_normal((n,2)))*np.array([.27,.09])/365**.5,ix),365))
        O[nm]=judge(L,B=100); print(nm); show4(O[nm])
    B=books(); print('books',pd.Series([v[1] for v in B.values()]).value_counts().to_dict()); L=pairs(B); print('pairs',pd.Series([l[0] for l in L]).value_counts().to_dict()); O['panel']=judge(L); print('panel'); show4(O['panel']); O['panel double cost']=judge(L,B=50,cost=2.); O['panel other pairs']=judge(pairs(B,seed=2),B=100); print('second draw'); show4(O['panel other pairs'])
    p=sorted((O['panel'][f'{s} against M50']['coin+other']['p'],s) for s in SC); mx=0; O['holm coin+other against M50']={}
    for i,(x,s) in enumerate(p): mx=max(mx,min(1,x*(6-i))); O['holm coin+other against M50'][s]=mx
    print('Holm',O['holm coin+other against M50'])
    # MINT itself
    M=real(); q=account(M,mint(M),parts=True,start='2015-10-01'); c=rf(M); irn=np.maximum(M.ir*365,0)/365; r1=2*(q.btc+q.btc_cost+q.funding)-0*c; g2=2*(q.gold+q.gold_cost+q.gold_cash)-c; F=pd.concat([r1-c,g2],axis=1); F.columns=['b','g']; W=weights(F,365,True); V=F.values; base=acct(V,np.full(len(V),.5),0)[365:]; cc=c.values[365:]; ix=boot(len(base),2000); rows=[]
    for s in ['M50']+SC:
        w=W[s] if s!='M50' else np.full(len(V),.5); x=acct(V,w,.0015)[365:]; k=base.std()/x.std(); d=(k*x-base); m=metrics(pd.Series(cc+x,F.index[365:]),pd.Series(cc,F.index[365:])); fl=lambda y:float(mdd(cc+y)); kf=solve(lambda k:fl(k*x),fl(base)); b_=x[ix]; b0=base[ix]; g_=36500*(b_.mean(1)*b0.std(1)/b_.std(1)-b0.mean(1)); rows.append(dict(scheme=s,avg_bitcoin=float(w[365:].mean()),ret=m['cagr'],fall=m['maxdd'],sharpe=m['sharpe_over_cash'],gain_same_swing=36500*float(d.mean()),se=float(g_.std()),gain_same_fall=100*float(cagr(cc+kf*x)-cagr(cc+base)),since2020=36500*float((k*x-base)[-2008:].mean())))
    T=pd.DataFrame(rows).set_index('scheme'); T.to_csv(OUT+'p4_mint.csv',float_format='%.3f'); print(T.round(2).to_string()); O['MINT']=T.to_dict('index'); save('p4',O)
