"""Candidates by day, before and after, and how long a paired paper test needs."""
from c6_combos import *; O={}
AL=pd.read_csv('/home/user/mint/research/refine/alloc/out/candidates_daily.csv',index_col=0,parse_dates=True); D=AL.index
def tstat_weeks(d,L):
    n=len(d)//L; b=d.values[len(d)-n*L:].reshape(n,L).sum(1); m=b.mean()/L; s=b.std(ddof=1)/L**.5; return dict(points=36500*m,daily_noise_points=100*s,weeks_t2=(2*s/m)**2/7,weeks_80=((2+.84)*s/m)**2/7)
if __name__=="__main__":
    S,Lg={},{}
    for f,tag in(('3%',''),('real',', real funding')):
        a=fin(WB,WG,f)[1]; b=fin(WB,WG,f,fs=.001,cfee=0.)[1]; c=fin(W2,G2,f)[1]
        Lg|={'MINT original'+tag:REC[f],'MINT refined (two funds)'+tag:a,'MINT refined (two own wallets)'+tag:b,'MINT + 200-day original'+tag:REC2[f],'MINT + 200-day refined'+tag:c}
    S={k:v.reindex(D) for k,v in Lg.items()}; S['GROWTH original']=dly['GROWTH'].reindex(D); S['GROWTH refined']=S['GROWTH original']+.9*(Lg['MINT + 200-day refined']-Lg['MINT + 200-day original']).reindex(D); S['CORE original']=dly['CORE'].reindex(D); S['CORE refined']=AL['CORE refined']; S['T-bills']=AL['T-bills']
    P=pd.DataFrame(S); assert P.notna().all().all() and P.index.max()<END; P.to_csv(OUT+'candidates_safe_daily.csv',float_format='%.8f',index_label='date'); pd.DataFrame({k:v['2015-10-01':] for k,v in Lg.items()}).to_csv(OUT+'candidates_safe_long_daily.csv',float_format='%.8f',index_label='date'); T_=P['T-bills']; R={}
    for k in P:
        if k=='T-bills': continue
        for w,s in(('2020',P[k]['2020':'2025-06-26']),('2022',P[k]['2022':'2025-06-26'])): m=metrics(s,T_.reindex(s.index)); R[f'{k} | {w}']=dict(ret=m['cagr'],fall=m['maxdd'],sharpe=m['sharpe_over_cash'],worst_day=m['worst_day'],years={int(y):round(100*float((1+v).prod()-1),1) for y,v in s.groupby(s.index.year)})
    for k,v in Lg.items(): s=v['2015-10-01':]; R[k+' | 2015']=dict(ret=100*float(cagr(s)),fall=100*float(mdd(s)))
    O['table']=R; [print(k,clean(v)) for k,v in R.items()]
    for a_,b_ in(('MINT refined (two funds)','MINT original'),('MINT refined (two own wallets)','MINT original'),('MINT refined (two funds), real funding','MINT original, real funding'),('GROWTH refined','GROWTH original'),('CORE refined','CORE original')): d=P[a_]-P[b_]; O['gain '+a_]=[36500*float(d.mean()),se(d)]; print('gain',a_,O['gain '+a_])
    # double costs, six hours late
    for f in MK:
        r2=K.ledger(MK[f],WB,WG,K.VARIANTS['recorded']|dict(mult=2.)).total; a2=fin(WB,WG,f,fp=.001,fs=.001,gside=.001)[1]; O[f'gain at doubled fees, {f}']=36500*float((a2-r2)['2020':'2025-06-26'].mean()); wl=np.r_[0.,WB[:-1]]; O[f'gain with orders six hours late, {f}']=36500*float((fin(wl,WG,f)[1]-K.ledger(MK[f],wl,WG,'recorded').total)['2020':'2025-06-26'].mean())
    print({k:round(v,2) for k,v in O.items() if 'gain at' in k or 'gain with' in k})
    # ---- paired test against version 1 of FWD-V1: no daily resets, no gold fund fee in it
    gl=pd.read_csv(f"{RAW}/b1/GLD.csv",parse_dates=['date']).set_index('date').close; gl=gl[gl.index<END]; gl=gl*np.exp(.004/365*(gl.index-gl.index[0]).days.values)
    for f,M in MK.items():
        q=account(M,BETS,parts=True); v1=q.total-q.resets+.5*q.wg*.004/365; rec=q.total
        Mg=NS(**vars(M)); Mg.pg=gl.reindex(M.days,method='ffill').values; rf_=run(Mg,WB,WG,every=24,off=0,coll=2,**FIN)[1]
        for nm,x in(('same gold price',fin(WB,WG,f)[1]),('gold fund at its own closes',rf_)):
            for w in('2020','2022'):
                d=(x-v1)[w:'2025-06-26']; z={f'{L}-day blocks':tstat_weeks(d,L) for L in(7,28,91)}; roll={n:float((d.rolling(7*n).sum().dropna()>0).mean()) for n in(4,8,13,26,52)}; O[f'refined against FWD-V1 version 1 | {f} | {nm} | {w}']=z|dict(share_of_windows_ahead=roll); print(f,nm,w,clean(z),clean(roll))
        O[f'version 1 of FWD-V1 over the record, points, {f}']=36500*float((v1-rec)['2020':'2025-06-26'].mean())
        x=fin(WB,WG,f)[1]; d=x-REC[f]; O[f'against the record itself, {f}']={w:{f'{L}':tstat_weeks(d[w:'2025-06-26'],L) for L in(7,28,91)} for w in('2020','2022')}
    print({k:v for k,v in O.items() if 'over the record' in k or 'against the record' in k}); save('final',O)
