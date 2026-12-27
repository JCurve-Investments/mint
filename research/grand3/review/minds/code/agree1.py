"""Own rebuild of AGREE-1 (RULE.md) from raw prices and my clues; clusters, by class, benchmark timing, moved clues, later clue."""
import json;from macro import *
SHR=False;c0=pd.read_pickle(MY+'clues.pkl');a1,a3,u=c0['a1'],c0['a3'],c0['u']['u'];a3=a3.assign(I=a3.I.fillna(0));z0=lambda x:x.fillna(0)
Y=pd.read_parquet('/home/user/w/data/raw/tech1/yahoo.parquet',columns=['date','m','adj','kind']);Y=Y[pd.to_datetime(Y.date)<E];Y['date']=pd.to_datetime(Y.date).astype('datetime64[ns]')
names=[m for m in Y[Y.kind!='share'].m.unique() if m not in('^VIX','^IRX','DX-Y.NYB','GLD')]
def cls(m):
    if m in('ZB=F','ZN=F','ZF=F','ZT=F','TLT'): return 'bond'
    if m.endswith('=X') or m in('6A=F','6B=F','6C=F','6E=F','6J=F','6M=F','6N=F','6S=F'): return 'fx'
    if m in('GC=F','SI=F'): return 'gold'
    if m in('CL=F','NG=F','HO=F','RB=F','HG=F','PL=F','PA=F'): return 'ind'
    return 'farm' if m.endswith('=F') else 'index'
G1,G3,E1,E3=(a1.G+a1.I)/2,(a3.G+a3.I)/2,(a1.G-a1.I)/2,(a3.G-a3.I)/2
def clue(c,s): 
    t={'index':(E1,E3,-u),'ind':(G1,G3,0*u),'gold':((a1.I-a1.B)/2,-a3.G,-u),'farm':(0*u,)*3,'bond':(-G1,-G3,-u),'fx':(-G1*s,-G3*s,-u*s)}[c];return sum(z0(x) for x in t)/3
cash=(fr('DGS3MO').reindex(C).ffill()/25200).fillna(0).values;T=[];KEY={}
for m in names:
    p=Y[Y.m==m].set_index('date').adj;p=p[p>0].reindex(C);c=cls(m);L=np.log(p);F=L.ffill(limit=5);r=F.diff();n=r.shift(-1);lim=.12 if c=='fx' else .35;bad=(r.abs()>lim)&(n.abs()>lim)&(np.sign(r)!=np.sign(n))&((r+n).abs()<.15);L=L.mask(bad);F=L.ffill(limit=5);r=F.diff().clip(-1.2,.8);r=np.expm1(r).clip(-.5,.5)
    if m.endswith('=F'): r=r.clip(-.25,.25)
    k={'bond':2e-4,'fx':2e-4}.get(c,3e-4 if m[0]=='^' else 5e-4)
    for sg in((1,-1) if c=='fx' else (1,)):
        q=sg*r;q=q.mask((q.abs().rolling(20).median()==0)&q.eq(0));lv=q.notna().values;l=np.log1p(q.fillna(0)).cumsum();a=l.values;v=((q.clip(-.25,.25)**2).ewm(halflife=40,min_periods=60,ignore_na=True).mean()**.5).values
        on=(a>np.r_[np.full(21,np.nan),a[:-21]])&lv&(np.cumsum(lv)-np.r_[np.zeros(300),np.cumsum(lv)[:-300]]>=250);us=(1 if m.endswith('=F') or m=='NZDUSD=X' else -1 if m.startswith('USD') else 0)*sg if c=='fx' else 0;KEY[(c,us)]=clue(c,us).values
        fin=cash if c=='index' or m=='TLT' else 0*cash;cum=np.cumsum(np.where(lv,np.r_[0,np.diff(a)]-fin,0));i=252;N=len(a)
        while i<N-2:
            if on[i] and not on[i-1] and np.isfinite(v[i]) and v[i]>=.0004:
                j=i+1
                while j<N-1 and on[j]: j+=1
                e,x=i+1,min(j+1,N-1)
                if x>e: T.append((m+('~' if sg<0 else ''),c,us,i,e,x,v[i],k,cum[x]-cum[e]-2*k))
                i=j
            else: i+=1
        if sg==1: globals().setdefault('RET',{})[m]=q
        if sg==-1: globals()['RET'][m+'~']=q
T=pd.DataFrame(T,columns='m c us i e x v k net'.split());T['R']=(T.net/(T.v*21**.5)).clip(-4,4);T['A']=[KEY[(c,s)][i] for c,s,i in zip(T.c,T.us,T.i)];T['yr']=C[T.i].year;T['q']=C[T.i].to_period('Q').astype(str);O={'trades':len(T),'sides':T.m.nunique()}
th=pd.read_parquet(RUN+'trades_mk.parquet');O['their trades']=len(th);T=T.reset_index(drop=True)
RR=pd.DataFrame(RET);live=RR.notna().sum(axis=1).clip(lower=20).values;rid,dd,pp=[],[],[];LG={m:np.log1p(RR[m].fillna(0)).values for m in RR}
for n,(m,e,x,v,k) in enumerate(zip(T.m,T.e,T.x,T.v,T.k)): w=.1/max(v*252**.5,.02);y=np.expm1(LG[m][e+1:x+1])*w;y[0]-=k*w;y[-1]-=k*w;rid.append(np.full(len(y),n));dd.append(np.arange(e+1,x+1));pp.append(y)
rid,dd,pp=map(np.concatenate,(rid,dd,pp))
def bk(s): return pd.Series(np.bincount(dd,weights=pp*np.asarray(s,float)[rid],minlength=len(C))/live,C)
def nm(b): s=(b**2).ewm(halflife=125,min_periods=100).mean()**.5*252**.5;return b*(.1/s).clip(upper=200).shift(2)
S=lambda A:np.where(A>0,1.5,np.where(A<0,.5,1.))
def pts(s,a='2008',b='2025-06-30',base=None,L=250,B=3000,seed=2):
    x=nm(bk(s))[a:b].fillna(0).values;y=nm(bk(np.ones(len(T)) if base is None else base))[a:b].fillna(0).values;f=lambda q:q.mean(-1)/q.std(-1)*252**.5;g=np.random.default_rng(seed);i=((g.integers(0,len(x),(B,len(x)//L+1))[:,:,None]+np.arange(L))%len(x)).reshape(B,-1);d=f(x[i])-f(y[i]);return [round(10*float(f(x)-f(y)),1),round(10*float(d.std()),1),'Sharpe',round(float(f(x)),2),round(float(f(y)),2)]
def dif(T,A,a=2008,b=2025,min_=1,by=['q']):
    ok=(T.yr>=a)&(T.yr<=b);d=T[ok].assign(s=np.sign(A[ok])).groupby(by+['s']).R.agg(['mean','size']).unstack();d=(d['mean'][1.]-d['mean'][-1.])[(d['size'][1.]>=min_)&(d['size'][-1.]>=min_)].dropna();return d
def tell(d): 
    q=d.groupby(level=0).mean() if d.index.nlevels>1 else d;m,s1=nw(q.values,0);_,s2=nw(q.values,4);y=q.groupby(q.index.str[:4]).mean();return dict(R=round(float(m),3),error_quarters=round(float(s1),3),error_4_quarters=round(float(s2),3),by_year=[round(float(y.mean()),3),round(float(y.std()/len(y)**.5),3)],quarters=len(q))
if __name__=='__main__':
    A=T.A.values;O['C3c, 2008 on']=tell(dif(T,A));O['C3c, 2000 to 2007']=tell(dif(T,A,2000,2007));O['size 1.5/.5, 2008 on']=pts(S(A));O['2000 to 2007']=pts(S(A),'2000','2007-12-31');O['size, 2008 on, blocks of a quarter']=pts(S(A),L=63);print(json.dumps(O,indent=0),flush=True)
    for c in('index','fx','ind','gold','bond'):
        t=T[T.c==c].reset_index(drop=True);O[f'C3c inside {c} only']=tell(dif(t,t.A.values,min_=1));w=np.where(T.c==c,1.,0);O[f'size rule inside {c} only']=pts(np.where(T.c==c,S(A),0),base=w)
    T['usd']=T.us;O['same quarter AND same class/side of the dollar']=tell(dif(T,A,by=['q','c','usd']));
    print(json.dumps(O,indent=0),flush=True)
    # how far is it plain macro timing? gain after the plain macro book of the same 10-year window
    g=(nm(bk(S(A)))-nm(bk(np.ones(len(T)))))['2008':].fillna(0);mix=pd.read_pickle(MY+'mix.pkl').mix['2008':].fillna(0);sp=RR['^GSPC']['2008':].fillna(0);base=nm(bk(np.ones(len(T))))['2008':].fillna(0)
    X=np.c_[np.ones(len(g)),mix,sp,base];b=np.linalg.lstsq(X,g.values,rcond=None)[0];e=g.values-X@b+b[0];mm,ss=nw(e,60);O['size gain by itself, points at the book swing']=[round(100*252*float(v),2) for v in nw(g.values,60)];O['size gain left after MIX3, S&P 500 and plain trend']=[round(float(mm)*25200,2),round(float(ss)*25200,2)];O['link of gain with MIX3']=round(float(g.corr(mix)),2)
    # later clue: rule text says clue on the ENTRY day, test used the signal day
    ix=T.i.values
    for lab,s in(('entry day',1),('5 sessions earlier',-5),('21 sessions earlier',-21),('63 sessions earlier',-63)): Z=np.array([KEY[(c,u_)][min(max(i+s,0),len(C)-1)] for c,u_,i in zip(T.c,T.us,ix)]);O['clue read at '+lab]=[tell(dif(T,Z))['R'],pts(S(Z))[:2],f'{(np.sign(Z)!=np.sign(A)).mean():.3f} signs differ']
    # other sizes seen or possible, single clues
    for lab,s in {'only agreeing trades (1/0)':np.where(A>0,1.,np.where(A<0,0,.5)),'1.25/.75':1+.25*np.sign(A),'ONLY opposite (.5/1.5)':2-S(A)}.items(): O['size '+lab]=pts(s)[:2]
    # moved clues, 500 times, whole years or free
    f0=int(np.searchsorted(C,pd.Timestamp('1998-01-01')));n1=len(C)-f0;KK={k:n for n,k in enumerate(KEY)};M=np.stack(list(KEY.values()));kn=np.array([KK[k] for k in zip(T.c,T.us)]);g=np.random.default_rng(3);d0=dif(T,A).mean();ns=np.r_[[0.]];P=[];p1=(nm(bk(S(A)))['2008':'2025-06-30']);sh=lambda x:float(x.mean()/x.std()*252**.5)
    for _ in range(400): j=int(g.integers(250,n1-250));Z=M[kn,f0+(ix-f0-j)%n1];P.append((dif(T,Z).mean(),sh(nm(bk(S(Z)))['2008':'2025-06-30'])))
    P=np.array(P);O['moved clues, 400: p of R, p of money, spread of R']=[round(float((1+(P[:,0]>=d0).sum())/401),3),round(float((1+(P[:,1]>=sh(p1)).sum())/401),3),round(float(P[:,0].std()),3)]
    y=(nm(bk(S(A)))-nm(bk(np.ones(len(T)))))['2008':].groupby(lambda t:t.year).sum()*100;O['gain by year']={int(a):round(float(b),1) for a,b in y.items()};O['years: mean, error']=[round(float(y[:-1].mean()),2),round(float(y[:-1].std()/len(y[:-1])**.5),2)]
    print(json.dumps(O,indent=0));json.dump(O,open('../out/agree.json','w'),indent=1)
