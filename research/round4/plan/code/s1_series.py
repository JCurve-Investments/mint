import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/round4/plan/code'); from eng import *
P=btc6(); tb=bill().reindex(DAYS).values; O={}
for nm,src in(('future','future'),('fund','fund')):
    g=gold(src); G,gv=gold_size(g)
    for v,ma in(('MINT',False),('MINT+200',True)):
        H=books(P,ma)[0]
        for fr in(False,True):
            F=funding(fr); a=record(P,H,g,G,gv,F,tb); b=refined(P,H,g,G,gv,F,tb); k=f'{v}|{nm}|{"real" if fr else "3%"}'; O[k+'|record']=a; O[k+'|refined']=b
            for t,x in(('record',a),('refined',b)): y=x[A:B_]; z=x['2015-10-01':]; s=lambda q:q.mean()/q.std()*365**.5; print(f"{k:22s} {t:8s} 2020: {growth(y):6.2f} / {fall(y):5.2f}  Sharpe {s(y):.2f}   since Oct 2015: {growth(z):6.2f} / {fall(z):5.2f}")
pd.DataFrame(O).to_parquet('/tmp/run/plan/series.parquet')
# later prices changed: earlier sizes must not move
Q=P.copy(); Q.iloc[9000:]*=1.7; assert all(np.array_equal(books(P,m)[0][:,:9000-1],books(Q,m)[0][:,:9000-1]) for m in(False,True)); print('later prices do not move earlier sizes')
