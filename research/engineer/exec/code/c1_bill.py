from led import *
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',200); rows=[]; tr=[]; cap=[]; W={}; fx=[]
ACC=[25e3,50e3,100e3,1e6]
for fu in(.03,'real'):
    M=world(fu); I=allin(M); I['C']=core_h(M,I['l'])
    for n in '123456':
        x=go(M,I,n); b=pts(x.bill); W[n,fu]=b
        for l,v in b.items(): rows.append(dict(candidate=n,funding=fu,line=l,points=v))
        if fu==.03:
            t=x.turn[A:Z].sum()/yrs; tr.append(dict(candidate=n,**t))
            if n!='1':
                j=100*x.jobs[A:Z]; c=dict(candidate=n)
                for q in j: c[q]=f'{j[q].mean():.1f} / {j[q].min():.1f} / {j[q].max():.1f}'
                if hasattr(x,'jm'): w=slice(DAYS.get_loc(T(A)),DAYS.get_loc(T(Z))+1); c|=dict(bills_low_hour=100*x.jm[w,0].min(),lowest_job=100*x.jm[w,1].min(),reserve_short_hours=100*x.jm[w,2].mean(),identity=x.jm[:,3].max(),coll_forgone=100*((x.jobs.coll_unhedged+x.jobs.coll_hedged)*IRG)[A:Z].sum()/yrs,pair_forgone=100*((x.jobs.coll_hedged+x.jobs.pair_funds)*IRG)[A:Z].sum()/yrs,crash_forgone=b.crash_idle,exch_forgone=b.exch_idle)
                else: c|=dict(bills_low_hour=j.bills_free.min(),crash_forgone=b.crash_idle)
                cap.append(c)
        if fu==.03 and n in '2456':
            base=x.r
            for a in ACC:
                big=a>=1e6; lk=dict(cf=(.0003+.00035)/2 if big else (.0005+.00035)/2,cx=(.0030+.0005)/2 if big else (.0080+.0005)/2)
                y=go(M,I,n,tick=1/a,mvfee=5/a,tbs=.0001); z=go(M,I,n,tick=1/a,mvfee=5/a,tbs=.0001,**lk); k=go(M,I,n,tick=1/a,mvfee=5/a,tbs=.0001,cx=.003 if big else .008,cf=.0003 if big else .0005)
                e=lambda q:err(q.r,base)[0]
                yb=pts(y.bill); fx.append(dict(candidate=n,account=a,tickets_pts=yb.tickets,moves_pts=yb.moves_fee,tbill_trades_pts=yb.tbill_trades,program_pts=24000/a,fixed_drag=e(y)-24000/a,list_mix_drag=e(z)-24000/a,kraken_both_drag=e(k)-24000/a,broker_orders=y.turn.n_broker[A:Z].sum()/yrs))
B=pd.DataFrame(rows); B['usd_25k'],B['usd_50k'],B['usd_100k'],B['usd_1m']=[B.points*a/100 for a in ACC]; B.to_csv(OUTX+'bill.csv',index=False,float_format='%.4f'); print(B.pivot_table(index='line',columns=['funding','candidate'],values='points',sort=False).round(3).to_string())
Tn=pd.DataFrame(tr).set_index('candidate'); Tn.to_csv(OUTX+'turnover.csv',float_format='%.3f'); print(Tn.T.round(2).to_string()); C=pd.DataFrame(cap).set_index('candidate'); C.to_csv(OUTX+'capital.csv',float_format='%.4g'); print(C.T.to_string()); F=pd.DataFrame(fx); F.to_csv(OUTX+'fixed_dollars.csv',index=False,float_format='%.3f'); print(F.round(3).to_string()); print('mean gross bill rate',100*IRG[-2008:].mean()*365,'net',100*M.ir[-2008:].mean()*365)
