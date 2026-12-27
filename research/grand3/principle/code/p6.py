import p1; from p1 import *; from p1b import book2
FUND={"EQ":"AIO AGD AOD BCX BGR BIF BMEZ BUI CET CLM CRF CHW CGO CHN CII DEX DIAX DNP ETG ETO ETJ ETB EVT EVG FAM FEN FFA FMY GF GGN GGT GGZ GLO GLU GLV GNT GRX GUT HTY IAE IDE IGA IGD IHD IRL JCE JRI JRS JTA LGI MCN MSD NIE NML QQQX RGT RMI SCD SPXX SRV STEW THQ THW TYG EMO CEM CTR NTG TTP KMF FIF FPL SRF BXMX".split(),
"MU":"EVN ENX EVM CXE CXH CMU MFM MIY MPA MUC MUE MVT MYN BNY BFZ BYM NAN NAC NKX NRK NXJ NMI NMT NPV NQP NUW NUO NXP NXN NXC VCV VPV VTN VKI OIA DTF AFB BKN BTA MAV MHI MHF".split()}
ALL=open("ylist2.txt").read().split(); FUND["BO"]=[x for x in ALL if x not in FUND["EQ"]+FUND["MU"]]
p1.MU,p1.BO,p1.EQ=FUND["MU"],FUND["BO"],FUND["EQ"]; _n=p1.nav; p1.nav=lambda p:("X"+p) if len(p)==4 and os.path.exists(D+"X"+p+".csv") else _n(p)
if __name__=="__main__":
    cl,nv,q,ret,T,miss,vol=frames("2025-06-30"); z=zed(q); O=dict(funds={g:sum(v==g for v in T.values()) for g in ("mu","bo","eq")},n_missing=len(miss)); A="1999"
    o,w=book2(z,ret,T,-1,0,cost=.001,a=A,b="2025-06-30"); O["MAIN net .1%"]=st(o.ex); O["net .2%"]=st(o.gross-2*o.cost); O["gross"]=st(o.gross); O["turnover, invested"]=[round(float(o.cost.mean()*252/.001),1),round(float(o.inv.mean()),2)]
    for a,b in (("1999","2015-12-31"),("2016","2025-06-30"),("2020","2025-06-30")): k=o[a:b]; O[f"{a} to {b[:4]}"]=dict(net1=st(k.ex),net2=st(k.gross-2*k.cost)["pts"],gross=st(k.gross)["pts"])
    for g in ("mu","bo","eq"):
        k=[x for x in cl.columns if T[x]==g]; oo,_=book2(z[k],ret[k],T,-1,0,a=A); O["group "+g]=st(oo.ex)
    O["P1's own rule on these funds, net .2%"]=st(book(z,ret,T,a=A,b="2025-06-30")[0].ex)
    rng=np.random.default_rng(5); pl=[]
    for _ in range(20): pl.append(st(book2(z.iloc[:,rng.permutation(z.shape[1])].set_axis(z.columns,axis=1),ret,T,-1,0,cost=0,a=A)[0].gross)["pts"])
    O["z of another fund, gross: mean, sd, max"]=[round(float(f(pl)),2) for f in (np.mean,np.std,np.max)]
    O["5 sessions later, net .1%"]=st(book2(z,ret,T,-1,0,lag=5,a=A)[0].ex)
    O["years"]={int(y):round(float(g.sum()*100),1) for y,g in o.ex.groupby(o.index.year)}
    px_=cl["2016":].median(); O["median price of a fund"]=round(float(px_.median()),1); O["median dollars traded a day since 2020"]=round(float((cl*vol)["2020":].median().median()))
    json.dump(O,open("../out/p6.json","w"),indent=1); o.to_csv(D+"../p6.csv"); pd.DataFrame(w,ret.index,ret.columns).to_parquet(D+"../p6_w.parquet"); [print(k,v) for k,v in O.items()]
