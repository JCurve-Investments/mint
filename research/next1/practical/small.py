"""Task 1 and 2: one net holding per market, smallest order, lots, carrying forward"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/institute/exec_capital')
from lib import *
import csv
@njit(cache=True)
def led(p,wb,vb,wg,pg,ses,ny,ir,mn,lot,near,carry,zone,fee,slip,sv,gmn,glot,sess,fix,bk):
    """mn, lot: share of the account. near 1: nearest lot, 0: cut down. sess 1: orders only at 18:00 on New York days. zone>=0: trade only beyond this width whatever the trigger. fix: money per order. -> daily returns, orders, traded, fees, share of time off target"""
    n=len(pg); E=1.; b=g=0.; o=np.zeros(n); C=np.zeros((n,7)); pend=False; pg_=False; lw=0.
    for d in range(n):
        e0=E
        for h in range(4):
            j=4*d+h
            if h==0 and d>0:
                r=pg[d]/pg[d-1]-1 if d<n else 0.
            X=.5*wb[j]*E; gap=X-b
            if wb[j]!=lw or (h==0 and abs(gap)>.02*E): pend=True
            lw=wb[j]; ok=(sess==0) or (h==3 and ny[d])
            go=pend and ok if zone<0 else (ok and (abs(gap)>zone*E or (wb[j]==0. and b>0)))
            if go:
                y=abs(gap)
                if lot>0: k=np.floor(y/(lot*E)+(.5 if near else 1e-9)); y=k*lot*E
                if gap<0 and y>b: y=b if lot==0 else np.floor(b/(lot*E)+1e-9)*lot*E
                if y>=mn*E*(1-1e-9) and y>0:
                    c=y*(fee+slip+sv*vb[j])+fix*E; E-=c; b+=y if gap>0 else -y; C[d,0]+=1; C[d,1]+=y/E; C[d,2]+=y*fee/E; C[d,3]+=c/E
                    pend=False      # repair after the first run: once an order is sent the rest under one lot waits for the next book change; before, it chased every price move
                elif not carry: pend=False
                if lot==0 and y>0 and y>=mn*E: pend=False
                if not carry: pend=False
            C[d,4]+=abs(X-b)/E/4
            x=(E-b-g)*ir[d]/4 if E-b-g>0 else (E-b-g)*(ir[d]+.05/365)/4
            f=p[j+1]/p[j]-1; E+=b*f+x-b*(bk/1460); b*=1+f
        # gold: finished session of this day, holding decided for it
        if d>0:
            pass
        rg=(pg[d]/pg[d-1]-1) if d>0 else 0.; E+=g*rg-g*.001/365; g*=1+rg
        if ses[d]:
            t=.5*wg[d]*E; gp=t-g
            if wg[d]!=(wg[d-1] if d else 0.) or abs(gp)>.02*E: pg_=True
            if pg_:
                y=abs(gp)
                if glot>0: y=np.floor(y/(glot*E)+(.5 if near else 1e-9))*glot*E
                if gp<0 and y>g: y=g
                if y>=gmn*E and y>0: E-=y*.0005+fix*E; g+=y if gp>0 else -y; C[d,5]+=1; C[d,6]+=y/E; pg_=False
        o[d]=E/e0-1
    return o,C
M=real(); I=targets(M,XR,'E1',{}); P6=M.p[::6]; PB=float(M.p[M.p>0][-24*5]); G=pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True); NY=np.isin(RD,G.index); print('BTC price used for .001 step',PB)
def go(wb=None,mn=0.,lot=0.,near=0,carry=1,zone=-1.,fee=.0005,slip=.0003,sv=.02,gmn=0.,glot=0.,sess=0,fix=0.,bk=0.): return led(P6,I.wb if wb is None else wb,I.vb,I.wg,I.pg,I.ses,NY,M.ir,mn,lot,near,bool(carry),zone,fee,slip,sv,gmn,glot,sess,fix,bk)
def line(a,ref,C):
    o={}
    for s in WINS:
        w=won(s); x,y=a[w],ref[w]; ix=eng.cb(w.sum(),1000,seed=5); k=s[2:4]; o|={'ret'+k:cagr(x),'fall'+k:float(fall(x)),'d'+k:cagr(x)-cagr(y),'e'+k:(cagr(x[ix])-cagr(y[ix])).std(),'swing'+k:100*(x-y).std()*365**.5,'n'+k:C[w,0].mean()*365,'turn'+k:C[w,1].mean()*365,'fee'+k:C[w,2].mean()*36500,'cost'+k:C[w,3].mean()*36500,'off'+k:C[w,4].mean()*100}
    return o
if __name__=='__main__':
    r0,_,_=account(M,XR,E1|dict(),{}); ACC=(5e3,1e4,25e3,1e5,1e6); STEP=.001*PB; rows=[]
    F=dict(spot=dict(fee=.001),contract=dict(fee=.0005),fund=dict(fee=.0005,sess=1,bk=.0025))
    ref={k:go(**v) for k,v in F.items()}
    w=won(WINS[0]); print('project E1 with hedge, crash',cagr(r0[w]),fall(r0[w]))
    allr=go(fee=.0005)[0]
    for k,v in F.items(): rows.append(dict(kind=k,acc=0,mn='ideal',**line(ref[k][0],ref[k][0] if k!='fund' else ref['contract'][0],ref[k][1])))
    for k,v in F.items():
        S=[('5',5,0),('10',10,0),('100',100,0),('.001BTC',STEP,STEP)] if k!='fund' else [('fraction $1',1,0),('whole share',61,61)]
        for a in ACC:
            for nm,m,l in S:
                g=dict(gmn=1/a) if nm!='whole share' else dict(gmn=66/a,glot=66/a)
                for vn,vv in (('carry',{}),('carry, nearest lot',dict(near=1)),('no carry',dict(carry=0))):
                    if vn=='carry, nearest lot' and not l: continue
                    x,C=go(mn=m/a,lot=l/a,**(v|vv|g)); rows.append(dict(kind=k,acc=a,mn=nm,form=vn,**line(x,ref[k][0],C)))
        for z in(.01,.02,.05): x,C=go(zone=z,**v); rows.append(dict(kind=k,acc=0,mn='zone',form=z,**line(x,ref[k][0],C)))
    # one decision hour: the five books of one hour, mean over hours of the numbers
    for mn in(0,.01,.02):
        L=[]
        for h in range(4):
            c={}; wb=inp(M,XR,c,False,None,**(E1|dict(hours=(h,)))).wb; x,C=go(wb=wb,mn=mn,fee=.0005); L.append(line(x,ref['contract'][0],C))
        D=pd.DataFrame(L); rows.append(dict(kind='contract',acc=0,mn='one hour',form=f'min {mn}',**D.mean())); rows.append(dict(kind='contract',acc=0,mn='one hour range',form=f'min {mn}',**(D.max()-D.min())))
    # the feared case: 20 books each sending its own orders, small ones thrown away
    BK=[inp(M,XR,{},False,None,**(E1|dict(hours=(h,),looks=(L,)))).wb for h in range(4) for L in (20,25,30,35,40)]
    y0=np.mean([go(wb=b_)[0] for b_ in BK],0)
    for a in ACC:
        for nm,m,l in (('10',10,0),('100',100,0),('.001BTC',STEP,STEP)):
            Z=[go(wb=b_,mn=20*m/a,lot=20*l/a,carry=0) for b_ in BK]; rows.append(dict(kind='contract',acc=a,mn=nm,form='20 books apart, lost',**line(np.mean([z[0] for z in Z],0),y0,np.sum([z[1] for z in Z],0)/1)))
    for a in ACC:
        for fx in(.35,1.):
            x,C=go(fix=fx/a,mn=1/a,**F['fund']); rows.append(dict(kind='fund',acc=a,mn='fixed fee',form=fx,**line(x,ref['fund'][0],C)))
        x,C=go(fix=1/a,zone=.02,**F['fund']); rows.append(dict(kind='fund',acc=a,mn='fixed fee, zone 2',form=1.,**line(x,ref['fund'][0],C)))
    R=pd.DataFrame(rows); R.to_csv('out_small.csv',index=False,float_format='%.4f'); pd.set_option('display.width',260); print(R[['kind','acc','mn','form','ret15','fall15','d15','e15','swing15','n15','fee15','cost15','turn15','off15','ret20','fall20','d20','e20','swing20','n20']].round(2).to_string())
