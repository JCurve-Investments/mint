"""Task 3 (and the fee table of task 2)"""
import sys; sys.dont_write_bytecode=True
from small import *
import types,copy,inspect
src=open('/home/user/mint/research/fusion/funding/lib.py').read(); a=src.index('@njit(cache=True)\ndef _plain'); b=src.index('def funds('); ns=dict(np=np,njit=njit,pd=pd,eng=eng); exec(src[a:b].replace('(cache=True)',''),ns); plain=ns['plain']
f=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',parse_dates=['time']); f=f[f.time<'2025-07-01']; fd=f.groupby(f.time.dt.floor('D')).last_funding_rate.sum()*365; act=fd.reindex(RD).fillna(.03).values; print('funding from',f.time.min(),'mean',fd.mean())
def run_(fund,ir=None,mult=1.):
    m=copy.copy(M); m.fund=fund; 
    if ir is not None: m.ir=ir
    r,L,S,H,O=ex(m,I,mult=mult); return r,S,L
def pl(ir=None,fee=.001):
    m=copy.copy(M)
    if ir is not None: m.ir=ir
    return plain(m,I,fee=fee)
P0,q=pl(); H={k:run_(np.full(len(RD),v) if not isinstance(v,str) else act) for k,v in {'0%':0.,'3%':.03,'6%':.06,'actual':'a'}.items()}
print('hedge 3% =',cagr(H['3%'][0][won(WINS[0])]))
for s in WINS:
    w=won(s); ix=eng.cb(w.sum(),1000,seed=5); print(s,'plain',round(cagr(P0[w]),2),{k:(round(cagr(v[0][w]),2),'less plain',round(cagr(v[0][w])-cagr(P0[w]),2),round((cagr(v[0][w][ix])-cagr(P0[w][ix])).std(),2),'fall',round(float(fall(v[0][w])),2)) for k,v in H.items()},'plain fall',fall(P0[w]))
Y=[]; sh=H['actual'][2][:-1]; 
r,S,L=H['actual']; pw=pd.read_csv('/home/user/mint/research/institute/exec_capital/daily_ledger.csv',index_col=0,parse_dates=True); short=-pw.short.reindex(RD).values
for y in range(2020,2026):
    w=np.asarray(RD.year==y)&(RD<=pd.Timestamp('2025-06-26')); g=lambda x:100*np.log1p(x[w]).sum()*(365/w.sum())
    Y.append(dict(year=y,funding=100*act[w].mean(),while_short=100*np.nansum(act[w]*short[w])/np.nansum(short[w]),short_share=100*np.nanmean(short[w]),tbill=36500*M.ir[w].mean(),received=36500*S[w][:,2].mean(),hedge_less_plain=g(r)-g(P0),at3=g(H['3%'][0])-g(P0),at0=g(H['0%'][0])-g(P0),err=100*(np.log1p(r[w])-np.log1p(P0[w])).std()*365**.5))
Y=pd.DataFrame(Y); Y.to_csv('out_hedge_year.csv',index=False,float_format='%.3f'); print(Y.round(2).to_string()); w20=won(WINS[1])
for tb in(.02,.03,.04,.05):
    ir=np.full(len(RD),(tb-.0025)/365); p,_=pl(ir); o=[]
    for fu in(0.,.02,.03,.04,.05,.06,.08): h=run_(np.full(len(RD),fu),ir)[0]; o.append((fu,round(cagr(h[w20])-cagr(p[w20]),2),round(cagr(h[won(WINS[0])])-cagr(p[won(WINS[0])]),2)))
    print('T-bill',tb,o,'break-even 2020',round(100*np.interp(0,[x[1] for x in o],[x[0] for x in o]),2))
w23=np.asarray(RD>=pd.Timestamp('2023-01-01'))&won(WINS[1]); print('since 2023 hedge less plain',cagr(H['actual'][0][w23])-cagr(P0[w23]),'coin fee .25,.40',[round(cagr(H['actual'][0][w23])-cagr(pl(fee=x)[0][w23]),2) for x in(.0025,.004)])
print('--- fees: return, difference from .05')
for k,kw in dict(contract={},fund=dict(sess=1,bk=.0025)).items():
    for fe in(0.,.0002,.0005,.001,.0025,.004):
        x,C=go(fee=fe,near=1,**kw); l=line(x,x,C); z,C2=go(fee=fe,zone=.02,**kw); print(k,fe,[round(l[c],2) for c in('ret15','fall15','fee15','cost15','turn15','ret20','fall20','fee20','cost20','turn20')],'zone 2: ',round(cagr(z[won(WINS[0])])-l['ret15'],2),round(cagr(z[w20])-l['ret20'],2))
