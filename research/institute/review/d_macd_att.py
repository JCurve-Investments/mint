"""own implementations of macd and att (and own E1 books) through the project's ledger; bank exam3 (spent), 28 worlds x 6"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/institute','/home/user/exam3']
from rules5 import *; import exam3,cyc5
def vol(q):
    v=[np.nan];s=None
    for i in range(1,len(q)):
        u=(q[i]/q[i-1]-1)**2; s=u if s is None else s*2**(-1/20)+u*(1-2**(-1/20)); v.append(s**.5)
    return np.array(v)
def book(q,f,v,extra):
    a=np.convolve(q,np.ones(200)/200)[:len(q)]; a[:199]=np.nan; H=np.zeros(len(q)); e=top=1.; h=0.; pb=pl=False
    for i in range(len(q)):
        if i: e*=1+h*(q[i]/q[i-1]-1); top=max(top,e)
        b=e<.85*top; l=bool(q[i]<a[i]); w=0.
        if f[i]>0 and v[i]==v[i]: w=min(.85,min(1,.4/(v[i]*365**.5))*f[i]*(.5 if b else 1)*(.5 if l else 1)*extra[i])
        if w==0: h=0.
        elif h==0 or abs(w-h)>.2 or b!=pb or l!=pl: h=w
        pb,pl=b,l; H[i]=h
    return H
def expo(q,n):   # own recursion, start corrected
    o=[];num=den=0.
    for x in q: num=num*(1-1/n)+x; den=den*(1-1/n)+1; o.append(num/den)
    return np.array(o)
def rstd(x,n,mn):
    o=np.full(len(x),np.nan)
    for i in range(len(x)):
        w=x[max(0,i-n+1):i+1]; w=w[w==w]
        if len(w)>=mn: o[i]=w.std(ddof=1)
    return o
def macdf(q,S,L,shape):
    z=(expo(q,S)-expo(q,L))/rstd(q,63,63); y=np.nan_to_num(z/rstd(z,252,126)); 
    if shape=='E1': return np.where(y>0,(1+np.minimum(np.maximum(y,0),1))/2,0)
    return np.where(y>0,np.minimum(y*np.exp(-y*y/4)/.89,1),0)            # published size, long side only
def attn(v):
    n=len(v); r=np.full(n,np.nan)
    for i in range(n):
        w=v[max(0,i-2499):i+1]; w=w[w==w]
        if len(w)>=10: r[i]=v[i]/w.mean()
    q=np.full(n,np.nan)
    for i in range(n):
        w=r[:i+1]; w=w[w==w]
        if len(w)>=100: q[i]=((w<r[i]).sum()+((w==r[i]).sum()+1)/2)/len(w)
    a=2-1.5*q; o=np.ones(n); num=den=0.
    for i in range(n):
        if a[i]==a[i]: num=num*(1-2/11)+a[i]; den=den*(1-2/11)+1
        if den: o[i]=num/den/1.25
    return o
def W(M,kind):
    p=M.p[::6][:-1]; n=len(p); R=[]
    for h in range(4):
        q=p[h::4]; v=vol(q); one=np.ones(len(q))
        if kind in('E1','att'):
            F=[]
            for L in(20,25,30,35,40): y=np.zeros(len(q)); y[L:]=(q[L:]/q[:-L]-1)/v[L:]/L**.5; F.append(np.where(y>0,(1+np.minimum(np.maximum(y,0),1))/2,0))
        else: F=[macdf(q,a,b,'E1' if kind=='macd' else 'pub') for a,b in((8,24),(16,48),(32,96))]
        ex=attn(v) if kind=='att' else one
        for f in F: b=book(q,f,v,ex); R.append(np.array([b[(j-h)//4] if j>=h else 0. for j in range(n)]))
    return np.mean(R,0)
if __name__=='__main__':
    P=[]
    
    O=[]
    for w in exam3.WORLDS:
        for h in range(6):
            M,x=exam3.make(w,h); sh={}; ir=M.ir[S0:]; acc5(M,x,{},sh); g=sh['G0']; k0=[k for k in sh if k[0]=='W'][0]; vb=sh[k0][0][1]
            for n in('E1','macd','att','macdpub'):
                wb=W(M,n); wt=min(1,1); r=account(M,x,{},{('B',):(wb,vb),('G',.15):sh[k0][1]})[0]; O.append((w,h,'own_'+n,cagr(r[S0:]),fall(r[S0:]),r[S0:].std()))
                if n!='macdpub': a=acc5(M,x,dict(C1[n]),sh); q=a[0]; O.append((w,h,'lab_'+n,cagr(q[S0:]),fall(q[S0:]),q[S0:].std())); wl=sh[[k for k in sh if k[0]=='W' and (k==k0 if n=='E1' else k[1:]==((n,'1'),))][0]][0][0]; P.append((n,np.abs(wl-wb).max(),np.abs(wl-wb).mean()))
            for z in(.7,.4): r=account(M,x,dict(k=z),{('B',):sh[k0][0],('G',.15):sh[k0][1]})[0]; O.append((w,h,f'k{z}',cagr(r[S0:]),fall(r[S0:]),r[S0:].std()))
            r=account(M,x,dict(k=1.3),{('B',):sh[k0][0],('G',.15):sh[k0][1]})[0]; O.append((w,h,'k1.3',cagr(r[S0:]),fall(r[S0:]),r[S0:].std())); O.append((w,h,'k0',cagr(ir),0.,0.))
    print(pd.DataFrame(P,columns=['n','max','mean']).groupby('n').agg({'max':'max','mean':'mean'}))
    D=pd.DataFrame(O,columns='world h name ret fall sw'.split()); A=D.groupby(['world','name']).agg(ret=('ret','mean'),fall=('fall','median'),sw=('sw','mean')).reset_index(); Z=[]
    for w,g in A.groupby('world'):
        g=g.set_index('name'); K=['k0','k0.4','k0.7','lab_E1','k1.3']
        for n in g.index:
            if n not in K: Z.append((w,n,g.ret[n]-np.interp(g.fall[n],g.fall[K],g.ret[K]),g.ret[n]-np.interp(g.sw[n],g.sw[K],g.ret[K]),g.ret[n],g.fall[n]))
    Z=pd.DataFrame(Z,columns='world n eqfall eqswing ret fall'.split()); Z=Z[Z.world.str[0]!='o']; print(Z.groupby('n')[['eqfall','eqswing','ret','fall']].agg(['mean','sem']).round(3).to_string())
