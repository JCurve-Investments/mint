"""Own D2, from raw files. Reads audit/rebuild.py's price, swing, gold and calendar helpers (that account was written without project code); the Bitcoin books and the account below are mine."""
import sys; sys.path.insert(0,'/home/user/mint/research/fusion/audit')
import rebuild as a,numpy as np,pandas as pd
DAY=a.DAY
def books(p,looks,one,gentle=True):
    """one: the smaller of gentle factor and (brake x 200-day rule); else their product"""
    n=len(p); T=np.zeros(n)
    for h in range(4):
        q=p[h::4]; m=len(q); v=a.swing(q); avg=pd.Series(q).rolling(200).mean().values
        for L in looks:
            size=0.; val=top=1.; wb=wl=False; out=np.zeros(m)
            for i in range(m):
                if i: val*=1+size*(q[i]/q[i-1]-1); top=max(top,val)
                b=val<.85*top; l=q[i]<avg[i]; want=0.
                if i>=L and q[i]>q[i-L] and v[i]==v[i]:
                    s=min((q[i]/q[i-L]-1)/(v[i]*L**.5),1.); g=(1+s)/2 if gentle else 1.; z=(.5 if b else 1.)*(.5 if l else 1.); want=min(min(.40/(v[i]*365**.5),1.)*(min(g,z) if one else g*z),.85)
                if want==0 or size==0 or abs(want-size)>.2 or b!=wb or l!=wl: size=want
                wb,wl=b,l; out[i]=size
            for i in range(m): T[4*i+h:min(4*i+h+4,n)]+=out[i]
    return T/4/len(looks)
def account(wb,fund='3%',crash=None,shift=0,kind='spliced',cost_b=.0012):
    p=PR[kind,shift]; wg,g=GO; f=np.full(len(DAY),.03/365)
    if fund=='actual': s=a.FU.groupby(a.FU.index.floor('D')).sum().reindex(DAY); f=np.where(s.notna(),s,f)
    ir=np.maximum(a.BILL.reindex(pd.date_range('2009-01-02',DAY[-1])).ffill().reindex(DAY).values/100-.0025,0)/365; E=1.; X=G=old=oldg=0.; R=[]; g0=np.r_[g[0],g[:-1]]; cr=np.zeros(len(DAY)) if crash is None else crash; tied=np.zeros(len(DAY)) if crash is None else np.full(len(DAY),.1)
    for d in range(len(DAY)):
        E0=E
        for s in range(4):
            if s==0:
                w=wg[d-1] if d else 0.; t=.5*w*E-G
                if w!=oldg or abs(t)>.02*E: E-=abs(t)*.0005; G+=t; oldg=w
            i=4*d+s; t=.5*wb[i]*E-X
            if wb[i]!=old or (s==0 and abs(t)>.02*E): E-=abs(t)*cost_b; X+=t; old=wb[i]
            m=X*(p[i+1]/p[i]-1); E+=m; X+=m; E+=((.375*E0-X)*f[d]+max(E0*(1-.375-tied[d])-G,0)*ir[d]-.375*E0*.0025/365)/4
        rg=g[d]/g0[d]-1+.003/365; E+=G*rg; G*=1+rg; E+=E0*cr[d]; R.append(E/E0-1)
    return pd.Series(R,DAY)
GO=a.gold(.2); PR={(k,0):a.price(k) for k in('spliced','coinbase')}
if __name__=='__main__':
    K=pd.read_csv('/home/user/mint/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True)['crash orders cautious']; K=K[K.index<a.END].reindex(DAY).fillna(0).values; rest=np.ones(len(K))
    for d in np.flatnonzero(K<-.01/10*1): pass
    print('K per 1 of account: worst days',np.sort(K)[:5],'sum',K.sum()); L5=(20,25,30,35,40); D={}; O=[]
    for k in('spliced','coinbase'):
        p=PR[k,0]; W={'X0':books(p,(30,),False,False),'X1':books(p,(30,),False),'L5':books(p,L5,False),'NS':books(p,(30,),True),'D2':books(p,L5,True)}
        for n,w in W.items():
            for f in('3%','actual'):
                for cn,cr in(('no crash income',None),('project crash income',K)):
                    if k=='coinbase' and (f!='3%' or cr is not None): continue
                    r=account(w,f,cr,kind=k); D[n,k,f,cn]=r; O.append((n,k,f,cn,*a.m(r,'2015-10-01'),*a.m(r,'2020-01-01')))
    O=pd.DataFrame(O,columns='form prices funding crash ret2015 fall2015 ret2020 fall2020'.split()); O.to_csv('rebuild_d2.csv',index=False,float_format='%.3f'); print(O.round(2).to_string()); pd.to_pickle(D,'/tmp/fu_review_own.pkl')
    def eq(x,y): u=x.std()/y.std(); return u
    ir=np.maximum(a.BILL.reindex(pd.date_range('2009-01-02',DAY[-1])).ffill().reindex(DAY)/100-.0025,0)/365
    for s in('2015-10-01','2020-01-01'):
        for riv in('X1','X0'):
            for n in('L5','NS','D2'):
                x=(D[n,'spliced','3%','project crash income']-ir)[s:'2025-06-26']; y=(D[riv,'spliced','3%','project crash income']-ir)[s:'2025-06-26']; c=ir[s:'2025-06-26']; u=x.std()/y.std(); z=c+u*y-max(u-1,0)*.015/365; cg=lambda q:100*np.expm1(np.log1p(q).mean()*365); print(s,n,'less',riv,'at equal swing',round(cg(x+c)-cg(z),2))
