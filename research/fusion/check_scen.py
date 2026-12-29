import scen; from scen import *; import time
rows=[]
for w in WORLDS:
    z=[]; t=time.time()
    for h in range(16):
        M,x=make(w,h); p=M.p[24*S0::24]; assert np.isfinite(M.p).all() and np.isfinite(M.fund).all() and (M.g>0).all() and len(M.kd)==DT and (M.H>=np.maximum(M.p[1:],M.p[:-1])-1e-6).all(); l=np.diff(np.log(p)); g=M.g[M.g.index>=eng.DAYS[S0]]; d=np.expm1(l); r=account(M,x,{},{})[0][S0:]; assert np.isfinite(r).all(),(w,h)
        z.append((100*np.expm1(l.mean()*365),100*l.std()*365**.5,100*d.min(),100*d.max(),fall(d),100*((g.iloc[-1]/g.iloc[0])**(1/3)-1),100*x['fund'][S0:].mean(),M.kd[S0:].sum()*10/3,cagr(r),fall(r)))
    rows.append([w]+list(np.median(z,0).round(1))+[round(max(q[9] for q in z),1),round(1000*(time.time()-t)/16)])
print(pd.DataFrame(rows,columns='world btc swing worst best fall gold fund crash x1ret x1fall x1max ms'.split()).to_string())
