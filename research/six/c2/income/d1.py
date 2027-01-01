from lib import *; import pickle
TT={m:trades(hd.load(m)[:'2016-12-31 23:59'],m,'2016-12-31') for m in M}; pickle.dump(TT,open('/tmp/inc_dev.pkl','wb'))
for m,T in TT.items(): a,b,n=bp({m:T},'F1',[M[m][0]]); print(m,T.index[0].date(),n,f'sd {T.ret.std():.1f} max {T.ret.abs().max():.0f} sigmax {T.sig.abs().max():.0f} F1 gross {a:+.2f} ({b:.2f})')
for u,g in U.items():
    for f in('F1','F2','F3'):
        s0,t0=st(book(TT,f,g,0)); s1,t1=st(book(TT,f,g)); s2,t2=st(book(TT,f,g,2)); a,b,n=bp(TT,f,g); print(f'{u:9}{f} gross bp {a:+.2f} ({b:.2f}) n {n} | Sharpe gross {s0:+.2f} net {s1:+.2f} (t {t1:+.1f}) twice {s2:+.2f}')
