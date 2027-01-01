from lib import *; import pickle
X={m:fixed.load(m) for m in M}; TT={m:trades(x,m) for m,x in X.items()}; pickle.dump(TT,open('/tmp/ovn.pkl','wb'))
f=lambda s:'%+.2f (t %+.1f)'%tuple(s); EU=[m for m in M if M[m][7]=='Europe']
b=group(TT); print('MAIN group net',f(st(b)),'gross',f(st(group(TT,k=0))),'twice',f(st(group(TT,k=2))))
for a,z in((None,'2016'),('2017',None),('2021',None)): print('   ',a,z,f(st(b[a:z])))
for fin in(1,2): print('    Europe with financing',fin,'bp a night:',f(st(group(TT,fin=fin))))
al,ri=group(TT,'long'),group(TT,'rise'); print('always long',f(st(al)),'fall less long',f(st(b-al)),'| buying after rise',f(st(ri)),'fall less rise',f(st(b-ri)))
print('S1 sell after rise net',f(st(-group(TT,'rise',0)-(group(TT,'rise',0)-group(TT,'rise',1)))))
for r in RG: print(r,'net',f(st(region(TT,r))),'gross',f(st(region(TT,r,k=0))),'| long gross',f(st(region(TT,r,'long',0))),'| rise gross',f(st(region(TT,r,'rise',0))))
for m,T in TT.items(): print(m,T.index[0].date(),T.index[-1].date(),len(T),'sd hold %.0f max %.0f'%(T.ret.std(),T.ret.abs().max()),'| gross bp a unit fall %+.2f (%.2f) n %d'%bp(TT,ms=[m]),'rise %+.2f (%.2f)'%bp(TT,'rise',[m])[:2],'| to 2016 %+.1f (%.1f), from 2017 %+.1f (%.1f)'%(*bp(TT,ms=[m],z='2017')[:2],*bp(TT,ms=[m],a='2017')[:2]),'all nights %+.2f'%T.ret.mean())
v=pd.read_csv('/tmp/vix_x.csv',index_col=0,parse_dates=True).iloc[:,0]; v=v[v.index<'2025-06-30']
for r in RG:
    ms=[m for m in M if M[m][7]==r]; big={m:TT[m].sig.abs()>TT[m].ss for m in ms}; w={m:TT[m].sr>TT[m].sr.expanding(120).median() for m in ms}
    # VIX of the evening before: last close dated before the day
    vv={m:pd.Series(v.reindex(TT[m].index-pd.Timedelta(days=1),method='ffill').values,TT[m].index)>v.expanding(250).median().reindex(TT[m].index-pd.Timedelta(days=1),method='ffill').values for m in ms}
    print(r,'P2 bp a night held, equal size:',{n:'%+.1f (%.1f) n %d'%bp(TT,ms=ms,mask={m:(k[m] if s else ~k[m]) for m in ms},unit=True) for n,k,s in(('big fall',big,1),('small fall',big,0),('own wild',w,1),('own calm',w,0),('VIX high',vv,1),('VIX low',vv,0))})
O={m:trades(x,m,out='own') for m,x in X.items()}; print('S2 out at own next opening, net',f(st(group(O))),{r:f(st(region(O,r))) for r in RG},'less long',f(st(group(O)-group(O,'long'))))
J={'jpxjpy':trades(X['jpxjpy'],'jpxjpy',out='lon2ny')}; print('S3 Japan London to New York gross bp %+.2f (%.2f) n %d'%bp(J),f(st(region(J,'Japan',k=0))))
P={r:{} for r in RG}
for k in range(-24,25):
    if abs(k)<2: continue
    Q={m:trades(x,m,30*k) for m,x in X.items()}; Q={m:T for m,T in Q.items() if len(T)>.6*len(TT[m])}
    for r in RG:
        g=region(Q,r,k=0)
        if g is not None: P[r][k]=g
pickle.dump(P,open('/tmp/ovn_p.pkl','wb'))
for r in RG: s={k:st(g)[0] for k,g in P[r].items()}; o=st(region(TT,r,k=0))[0]; print('placebo',r,len(s),'own gross',round(o,2),'rank',1+sum(a>o for a in s.values()),'mean',round(np.mean(list(s.values())),2),'top',sorted(((round(a,2),k/2) for k,a in s.items()))[-4:])
rng=np.random.default_rng(1); Z={r:{k:g.reindex(D[D>=region(TT,r).index[0]]).fillna(0).values for k,g in P[r].items()} for r in RG}; n=len(D); A={r:{k:np.r_[np.full(n-len(z),np.nan),z] for k,z in Z[r].items()} for r in RG}; s=[]
for _ in range(2000): y=np.nanmean([A[r][rng.choice(list(A[r]))] for r in RG],0) if 0 else None; c=np.array([A[r][list(A[r])[rng.integers(len(A[r]))]] for r in RG]); c=c[:,~np.isnan(c).all(0)]; y=np.nanmean(c,0); s.append(y.mean()/y.std()*252**.5)
o=st(group(TT,k=0))[0]; print('placebo group: own gross %.2f beaten by %.1f%% of draws, mean %.2f'%(o,100*np.mean(np.array(s)>o),np.mean(s)))
