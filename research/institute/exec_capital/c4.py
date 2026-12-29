from lib import *
M=real(); I=targets(M,XR,'E1',{}); ir=M.ir; act=eng.world('real').fund; calendar(RD); rows=[]; k=[]
def run_(n,M_,base,**z):
    t=ex(M_,I,**z); H=t[3]; day=np.repeat(np.arange(len(RD)),24)
    for a in WINS:
        on=won(a); hh=on[day]; j=judge(t[0],base[0],ir,n,a,t[2],base[2]); s=36500*(t[2][on]-base[2][on]).mean(0); src=dict(zip(SRC,s)); L=t[1]; j|=dict(d_btc=src['coins']+src['short'],d_fund=src['funding'],d_tbill=src['tbill']+src['gfin'],d_owed=src['owed'],d_crash=src['crash'],d_gold=src['gold'],d_cost=s[7:14].sum(),mean_K=100*H[hh,2].mean(),Tmin=100*(H[hh,0]+(z.get('GF',0)*H[hh,6])).min(),freemin=100*(H[hh,0]+z.get('GF',0)*H[hh,6]+np.minimum(H[hh,1],0)).min(),mult=H[hh,9].min(),moves=(L[on.nonzero()[0][-1],12]-L[on.nonzero()[0][0],12])/on.sum()*365,atex=100*(H[hh,1]+H[hh,2]+H[hh,3]).max()); rows.append(j)
b=ex(M,I); run_('E1',M,b)
for q in (0.,.05,.15): run_(f'crash {q:.0%}',M,b,crash=q)
for n,z in {'sweep 2%, 24 h':dict(zs=.02),'sweep 1%, 24 h':dict(zs=.01),'sweep .2%, 24 h':dict(zs=.002),'sweep 1%, 72 h':dict(zs=.01,P=dict(delay=72)),'E1, 72 h':dict(P=dict(delay=72)),'both ways 2%':dict(zs=.02,P=dict(zd=.02)),'both ways 1%':dict(zs=.01,P=dict(zd=.01)),'target +2% there':dict(P=dict(Dt=.02)),'target +4% there':dict(P=dict(Dt=.04))}.items(): run_(n,M,b,**z)
for g in (.0025,.005,.01): run_(f'gold contract, financing T-bill +{100*g:.2f}',M,b,GF=.9,gs=g,P=dict(gfee=0.))
run_('gold fund at .40% fee',M,b,P=dict(gfee=.004))
for f,nm in ((0.,'0%'),(None,'3%'),(act,'actual')):
    m=copy.copy(M); 
    if f is not None: m.fund=np.broadcast_to(f,M.fund.shape).astype(float).copy()
    bb=ex(m,I)
    if f is not None: run_(f'E1 fund {nm}',m,bb)
    for q in (.25,.30,.45): run_(f'coins {q} fund {nm}',m,bb,coins=q)
d=pd.DataFrame(rows); d.to_csv('out_c4.csv',index=False,float_format='%.3f'); print(d.drop(columns=['cost','saved','timing']).round(2).to_string())
