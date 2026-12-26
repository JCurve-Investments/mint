from led import *; import time,itertools
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',300)
def books(M,ma,ev,brake=.15):
    p=M.p[::6][:-1]; o=[]
    for h in range(4):
        q=p[h::4]; v=evol(q); s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; m=pd.Series(q).rolling(200).mean().values; lo=np.where(m==m,q<m,False); o.append(book(q,s,v,lo,.4,365.,ma,ev,brake,False)[0])
    return o,p
def join(o,n):
    W=np.zeros((4,n))
    for h in range(4): W[h]=np.repeat(np.r_[0.,o[h]],4)[4-h:][:n]
    return W.mean(0)
@njit(cache=True)
def held(H,miss,ok,hard):
    """H wished size per decision; a missed change is repaired at the next decision (ok: a decision is possible), or with hard only at the next change"""
    o=np.zeros(len(H)); x=0.; want=0.; wait=False
    for i in range(len(H)):
        ch=H[i]!=want; want=H[i]
        if ch: wait=miss[i]
        elif wait and ok[i] and not hard: wait=False
        if not wait: x=want
        o[i]=x
    return o
def orders(o,p,wg,g,ses,cw=.125):
    """list of (book, index, value lost if missed for one decision)"""
    L=[]; a=DAYS.get_loc(T(A)); z=DAYS.get_loc(T(Z))
    for h,H in enumerate(o):
        q=p[h]; j=np.flatnonzero(np.diff(H,prepend=0)!=0); nx=np.r_[q[1:]/q[:-1]-1,0]; L+=[(h,i,cw*(H[i]-H[i-1])*nx[i]) for i in j if a<=i<=z]
    s=np.flatnonzero(ses); pos={v:k for k,v in enumerate(s)}
    for i in np.flatnonzero(np.diff(wg,prepend=0)!=0):
        if a<=i<=z and pos[i]+1<len(s): L.append((9,i,.5*(wg[i]-wg[i-1])*(g[s[pos[i]+1]]/g[i]-1)))
    return L
def missed(L,share,seed=None):
    n=round(share*len(L))
    if seed is None: return sorted(L,key=lambda x:-x[2])[:n]
    return [L[i] for i in np.random.default_rng(seed).choice(len(L),n,replace=False)]
class Forms:
    def __init__(s,M):
        s.M=M; s.I=allin(M); s.I['C']=core_h(M,s.I['l']); s.O={}
        for b,(ma,ev) in dict(m=(False,False),l=(True,False),e=(True,True)).items():
            o,p=books(M,ma,ev); assert np.array_equal(join(o,len(p)),s.I[b].wb); s.O[b]=(o,orders(o,[p[h::4] for h in range(4)],s.I[b].wg,s.I[b].pg,s.I[b].ses))
        C=s.I['C']; s.O['c']=([C.h],orders([C.h],[C.f],s.I['l'].wg,s.I['l'].pg,s.I['l'].ses,cw=.5)); s.memo={}
    def inp(s,b,ms,delay,hard=False):
        """ms: None, (share, seed) ; returns inputs with missed and late orders"""
        key=(b,ms,delay,hard)
        if key in s.memo: return s.memo[key]
        o,L=s.O[b]; I=s.I['l' if b=='c' else b]; wg=I.wg; ses=I.ses; q=[np.zeros(ND,bool) for _ in o]; mg=np.zeros(ND,bool)
        if ms:
            for h,i,_ in missed(L,*ms): (mg if h==9 else q[h])[i]=True
        okb=I.ses if b=='c' else np.ones(ND,bool); o2=[held(H,m,okb,hard) for H,m in zip(o,q)]; wg=held(wg,mg,ses,hard)
        if b=='c':
            h=o2[0]
            if delay: j=np.flatnonzero(ses); h=h.copy(); last=0.; y=np.zeros(ND); prev=0.
            if delay:
                for i in range(ND):
                    if ses[i]: last=prev; prev=o2[0][i]
                    y[i]=last
                h=y
            r=(h,wg)
        else:
            w=join(o2,len(I.wb)); k=int(delay)//6; w2=np.r_[np.zeros(k),w[:len(w)-k]]; assert k==0 or np.array_equal(w2[k:],w[:-k]); r=NS(**vars(I)|dict(wb=w2,wg=wg))
        s.memo[key]=r; return r
    def run(s,n,ms=None,delay=0,hard=False,M=None,storm=None,mf=1.,msl=1.,**k):
        M=M or s.M; b='c' if n=='3' else CAND[n][0]; I=s.inp(b,ms,delay,hard)
        if n=='1': return record_x(M,I,mf=mf,ms=msl,storm=storm)
        if n=='3': return core(M,s.I['l'],C=s.I['C'],hh=I[0],wg=I[1],mf=mf,ms=msl,storm=storm,kdm=max(mf,msl)-1)
        return led(M,I,**(CAND[n][1]|k|dict(mf=mf,ms=msl,kdm=max(mf,msl)-1)),storm=storm)
g=lambda x:cagr(x.r[A:Z]); f=lambda x:fall(x.r[A:Z])
PLAN={'1':13.6,'2':14.2,'3':9.8,'4':12.8,'5':13.9,'6':14.2}; MS={'3%':world(.03),'0%':world(0.),'11%':world(.11),'real':world('real')}; M=MS['3%']; F=Forms(M); BILL=100*np.expm1(np.log1p(M.ir[DAYS.get_loc(T(A)):DAYS.get_loc(T(Z))+1]).mean()*365)
base={n:g(F.run(n)) for n in CAND}; plan=lambda n,x:100*((1+PLAN[n]/100)*(1+x/100)/(1+base[n]/100)-1)
hl=np.log(M.H/M.L).reshape(ND,24); rv=np.sqrt((np.diff(np.log(M.p)).reshape(ND,24)**2).sum(1)); a0=DAYS.get_loc(T(A)); cutv=np.quantile(rv[a0:],.99); ST=np.where(rv>=cutv,2.5,1.); STO=np.where(rv>=cutv,10.,1.)
if __name__=='__main__':
    # look-ahead: change all later prices; earlier late and missed sizes must be the same
    Q=NS(**vars(M)); Q.p=M.p.copy(); Q.p[24*2500:]*=1.6; F2=Forms(Q); c=0
    for b in 'mle':
        for d in(6,12,24): x,y=F.inp(b,None,d),F2.inp(b,None,d); assert np.array_equal(x.wb[:9999],y.wb[:9999]); assert not np.array_equal(x.wb,y.wb); c+=1
        k=[z for z in F.O[b][1] if z[1]<2490]; qq=[np.isin(np.arange(ND),[i for h,i,_ in k[::20] if h==j]) for j in range(4)]; assert all(np.array_equal(held(o,m,np.ones(ND,bool),False)[:2490],held(o2,m,np.ones(ND,bool),False)[:2490]) for o,o2,m in zip(F.O[b][0],F2.O[b][0],qq))
    x,y=F.inp('c',None,24),F2.inp('c',None,24); assert np.array_equal(x[0][:2499],y[0][:2499]); print('look-ahead checks passed',c,'orders',{b:len(v[1]) for b,v in F.O.items()},'bills',BILL,'storm days',int((ST[a0:]>1).sum()))
    # one at a time
    R=[]; b={n:F.run(n) for n in CAND}
    def add(nm,fn):
        for n in CAND:
            x=fn(n); xs=x if isinstance(x,list) else [x]; gg=np.mean([g(y) for y in xs]); R.append(dict(condition=nm,candidate=n,growth=gg,fall=np.mean([f(y) for y in xs]),planned=plan(n,gg),worst=min(g(y) for y in xs),closed=max(getattr(y,'closed',0) for y in xs),cover=min(getattr(y,'cov',9) for y in xs)))
    add('base',lambda n:b[n])
    for q in(2,3): add(f'fees x{q}',lambda n:F.run(n,mf=q))
    for q in(2,4): add(f'slippage x{q}',lambda n:F.run(n,msl=q))
    add('slippage x1, x10 on storm days',lambda n:F.run(n,storm=STO)); add('slippage x4, x10 on storm days',lambda n:F.run(n,msl=4,storm=ST))
    for q in(6,12,24,48,120): add(f'Bitcoin order {q} h late',lambda n:F.run(n,delay=q))
    for sh in(.05,.10):
        add(f'{100*sh:.0f}% missed, random, next day',lambda n:[F.run(n,ms=(sh,s)) for s in range(20)]); add(f'{100*sh:.0f}% missed, worst, next day',lambda n:F.run(n,ms=(sh,None))); add(f'{100*sh:.0f}% missed, random, until next order',lambda n:[F.run(n,ms=(sh,s),hard=True) for s in range(20)])
    add('5% missed, worst, until next order',lambda n:F.run(n,ms=(.05,None),hard=True))
    for q in(72,168,336): add(f'transfers {q} h',lambda n:F.run(n,delay_=q) if 0 else (F.run(n) if n in '13' else led(M,F.I[CAND[n][0]],**CAND[n][1]|dict(delay=q))))
    for q in('0%','11%','real'): add(f'funding {q}',lambda n:F.run(n,M=MS[q]))
    O=pd.DataFrame(R); O.to_csv(OUTX+'one_at_a_time.csv',index=False,float_format='%.3f')
    for v in('growth','fall','planned','worst','cover'): print(v); print(O.pivot_table(index='condition',columns='candidate',values=v,sort=False).round(2).to_string())
    # factorial
    t0=time.time(); R=[]
    for (fk,MM),mf,(sl,st),dl,(mk,mss),tr in itertools.product(MS.items(),(1,2,3),((1,None),(2,None),(4,None),(4,ST)),(0,6,12,24),(('none',[None]),('5% random',[(.05,s) for s in range(4)]),('10% random',[(.10,s) for s in range(4)]),('worst 5%',[(.05,None)])),(24,72,168)):
        for n in CAND:
            if n in '13' and tr>24: continue
            xs=[]
            for m in mss:
                bb='c' if n=='3' else CAND[n][0]; I=F.inp(bb,m,dl)
                if n in '13': x=F.run(n,ms=m,delay=dl,M=MM,storm=st,mf=mf,msl=sl)
                else: x=led(MM,I,storm=st,**(CAND[n][1]|dict(mf=mf,ms=sl,kdm=max(mf,sl)-1,delay=tr)))
                xs.append((g(x),f(x),getattr(x,'closed',0),getattr(x,'cov',9)))
            y=np.array(xs); R.append((fk,mf,f'{sl}'+('+storm' if st is not None else ''),dl,mk,tr,n,y[:,0].mean(),y[:,1].mean(),y[:,2].max(),y[:,3].min()))
    Q=pd.DataFrame(R,columns='funding fees slippage late missed transfers candidate growth fall closed cover'.split())
    Q=pd.concat([Q]+[Q[Q.candidate.isin(['1','3'])].assign(transfers=t) for t in(72,168)]); Q['planned']=[plan(n,x) for n,x in zip(Q.candidate,Q.growth)]; Q.to_csv('/tmp/eng_exec/factorial.csv',index=False,float_format='%.3f'); print(len(Q),time.time()-t0)
