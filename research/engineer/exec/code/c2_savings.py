from led import *
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',300); rows=[]; W=slice(DAYS.get_loc(T(A)),DAYS.get_loc(T(Z))+1)
def daily(I,h):                                                            # all four books' orders sent once a day, at hour 6h
    w=I.wb.reshape(-1,4); f=I.wb.copy(); q=np.repeat(I.wb[h::4],4); f=np.r_[np.zeros(h),q][:len(I.wb)]; assert all(f[i]==I.wb[(i-h)//4*4+h] for i in range(4000,4100)); return NS(**vars(I)|dict(wb=f))
HARD=dict(coin=.0025)
S={'a coin fund .14%':dict(ffee=.0014),'a coin fund .15%':dict(ffee=.0015),'a2 gold fund .09%':dict(gfee=.0009),'b T-bill fund .09%, .01% a trade':dict(ded=.0009,tbs=.0001),'c1 crash dollars earn all the T-bill rate':dict(ki=1.),'c2 crash dollars earn half':dict(ki=.5),'c3 exchange dollars earn half':dict(di=.5),'d coins .30':dict(S=.30),'e zones 5 points':dict(zc=.05,zn=.05,zg=.05),'f coin correction joins trend orders':dict(opp=1.),'i transfers checked weekly':dict(chk=7),'l coin corrections in funds only':dict(fundonly=1.),'contract .035% (Deribit list)':dict(cf=.00035),'coins .05% (Deribit list)':dict(cx=.0005),'coins .40%':dict(cx=.004),'coins .80%':dict(cx=.008),'coins .40%, funds only':dict(cx=.004,fundonly=1.),'coins .80%, funds only':dict(cx=.008,fundonly=1.),'slippage as measured (.005%, no volatility part)':dict(slip=.00005,sv=0.),
 'COMBINED arithmetic: a .15 + b':dict(ffee=.0015,ded=.0009,tbs=.0001),'COMBINED + l, coins .10%':dict(ffee=.0015,ded=.0009,tbs=.0001,fundonly=1.),'COMBINED + l, coins .80%':dict(ffee=.0015,ded=.0009,tbs=.0001,fundonly=1.,cx=.008),'COMBINED + l + half interest on crash and exchange dollars':dict(ffee=.0015,ded=.0009,tbs=.0001,fundonly=1.,ki=.5,di=.5)}
COST=[c for c in LINES if c not in('funding_paid','funding_received')]
for fu in(.03,'real'):
    M=world(fu); I=allin(M); C=I['C']=core_h(M,I['l'])
    for n in '23456':
        b=go(M,I,n); tot=lambda x:pts(x.bill)[[c for c in x.bill if c not in('funding_paid','funding_received')]].sum()
        def add(nm,x,base=b,**e): g,s=err(x.r,base.r); rows.append(dict(candidate=n,funding=fu,change=nm,gain=g,error=s,bill_saving=tot(base)-tot(x),growth=cagr(x.r[A:Z]),fall=fall(x.r[A:Z]),cover=getattr(x,'cov',np.nan),closed=getattr(x,'closed',np.nan),bills_low=100*x.jm[W,0].min() if hasattr(x,'jm') else np.nan,**e))
        add('base',b)
        if n=='3':
            for nm,k in (('a coin fund .14%',dict(ffee=.0014)),('a coin fund .15%',dict(ffee=.0015)),('a2 gold fund .09%',dict(gfee=.0009)),('b T-bill fund .09%, .01% a trade',dict(ir=grossir(.0009))),('c1 crash dollars earn all the T-bill rate',dict(ki=1.)),('c2 crash dollars earn half',dict(ki=.5)),('COMBINED arithmetic: a .15 + b',dict(ffee=.0015,ir=grossir(.0009)))): add(nm,core(M,I['l'],C=C,**k))
            continue
        s=CAND[n]; k0=dict(s[1])
        for nm,k in S.items():
            if n=='2' and ('crash dollars' in nm): continue
            if 'crash and' in nm and n=='2': k=k|dict(ki=0.)
            if k.get('S') and n=='4': pass                                     # .30 is multiplied by .90 as well
            add(nm,led(M,I[s[0]],**(k0|k)))
        for f in(.004,.008): add(f'l against the same fee {100*f:.2f}%',led(M,I[s[0]],**(k0|dict(cx=f,fundonly=1.))),base=led(M,I[s[0]],**(k0|dict(cx=f))))
        for h in range(4): add(f'g all orders at {6*h:02d}:00',led(M,daily(I[s[0]],h),**k0))
Q=pd.DataFrame(rows); Q.to_csv(OUTX+'savings_runs.csv',index=False,float_format='%.4f')
for v in('gain','error','bill_saving'): print(v); print(Q.pivot_table(index='change',columns=['funding','candidate'],values=v,sort=False).round(3).to_string())
print(Q[Q.funding==.03].pivot_table(index='change',columns=['candidate'],values=['cover','bills_low','fall','closed'],sort=False).round(2).to_string())
x=Q[(Q.candidate=='5')]; 
M=world(); I=allin(M); R=go(M,I,'5'); print('T-bills under 12,10,5 points, share of days (lowest hour)',[(100*(R.jm[W,0]<q).mean()).round(1) for q in(.12,.10,.05)]); print(cagr(daily(I['m'],0).wb*0)) if 0 else None
