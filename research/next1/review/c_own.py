"""C: own small ledger, six-hour steps since 2020: E1's net Bitcoin and gold. PLAIN: coins, .10% fee. HEDGED: 37.5% coins always, contract for the difference, .05% fee, coins put right when 2.5 points off"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/next1/review')
from a_rule import *
f=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',parse_dates=['time']); f=f[f.time<'2025-07-01']; fd=f.groupby(f.time.dt.floor('D')).last_funding_rate.sum().mul(365).reindex(RD[:ND]).fillna(.03).values
def led(hedge,F,ir,fee=None):
    w=.5*I.wb; E=1.; c=s=g=0.; o=np.zeros(ND); S=0.; ns=0; prev=0.
    fc=.001 if fee is None else fee; ff=.0005
    for d in range(ND):
        e0=E; 
        if d: r=I.pg[d]/I.pg[d-1]-1; g0=g; g*=1+r; E+=g0*r-g0*.001/365
        if I.ses[d] and (d==0 or I.wg[d]!=I.wg[d-1] or abs(.5*I.wg[d]*E-g)>.02*E): E-=abs(.5*I.wg[d]*E-g)*.0005; g=.5*I.wg[d]*E
        for h in range(4):
            i=4*d+h; x=w[i]*E; sl=.0003+.02*I.vb[i]; go=w[i]!=prev or (h==0 and abs(x-c-s)>.02*E); prev=w[i]
            if hedge:
                if abs(c-.375*E)>.025*E: y=.375*E-c; E-=abs(y)*(fc+ff); c+=y; s-=y
                if go: y=x-c-s; E-=abs(y)*(ff+sl); s+=y
            elif go: y=x-c; E-=abs(y)*(fc+sl); c+=y
            r=P[i+1]/P[i]-1; cash=E-c-g-(max(s,0) if 0 else 0); E+=(c+s)*r-s*F[d]/1460+cash*(ir[d] if cash>0 else ir[d]+.05/365)/4-(.0003/1460*c if hedge else 0); c*=1+r; s*=1+r
        S+=-s/E if RD[d]>=pd.Timestamp('2020-01-01') else 0; o[d]=E/e0-1
    return o,S/W2.sum()
con=lambda x:np.full(ND,x)
p,_=led(0,fd,M.ir); 
for n,F in(('real',fd),('3%',con(.03)),('0',con(0.))):
    q,S=led(1,F,M.ir); d=q-p; print('funding',n,'hedge less plain since 2020 %.2f (%.2f), mean short %.3f'%(cagr(q[W2])-cagr(p[W2]),err(d[W2]),S),'by year',{y:round(36500*d[(RD[:ND].year==y)&W2].mean(),2) for y in range(2020,2026)},'since 2023 %.2f'%(36500*d[W2&(RD[:ND]>=pd.Timestamp('2023-01-01'))].mean()))
base=None
for tb in(.02,.03,.04,.05):
    ir=con((tb-.0025)/365); a=cagr(led(0,fd,ir)[0][W2]); v=[cagr(led(1,con(x),ir)[0][W2])-a for x in(0,.03,.06)]; b=np.interp(0,v,[0,.03,.06]); base=base or a; print(f'T-bills {tb}: plain {a:.2f} (against 2%: {a-base:+.2f}), hedge at 0/3/6% {np.round(v,2)}, break-even {100*b:.2f}%')
ir0=M.ir[W1].mean()*36500; pl=led(0,fd,M.ir)[0]; k=con(ir0/36500); print('average bills less .25 since Oct 2015 %.2f; plain money at bills incl crash money: %.2f of the account'%(ir0,1-.5*np.mean(I.wb[4*np.argmax(W1):])-.5*I.wg[W1].mean()))
