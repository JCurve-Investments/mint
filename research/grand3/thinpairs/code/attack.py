"""After the opening (description, nothing chosen from it): what can go wrong with the confirm result."""
import sys; from confirm import *
def money(z,I,use,col,W,N,mask=None,part=.5):
    v=np.minimum(W/N,part*z.under)*z.net/100*z[col]; v=v*mask if mask is not None else v; x=v.groupby(z.m).sum().reindex(use).fillna(0)/I.days[use]*30.4/W*100; t_=np.array([TB.get(m,0) for m in use]); return dict(mean=round(float(x.mean()),2),se=round(float(x.std(ddof=1)/len(x)**.5),2),median=round(float(x.median()),2),negative=int((x<0).sum()),months=len(x),since_july_2024=round(float(x[x.index>="2024-07"].mean()),2),above_tbill=round(float((x-t_).mean()),2))
if __name__=="__main__":
    z=pd.read_parquet(f"{D}fills_confirm.parquet"); I=pd.read_csv("../out/months_confirm.csv",index_col=0); use=I.index[I.pairs>=20]; O={}
    b=z.assign(day=z.day//5); O["H1, error by blocks of 5 days"]=cl(b); O["H1 since July 2024"]=cl(z[z.m>="2024-07"]); O["H1 since January 2025"]=cl(z[z.m>="2025-01"])
    O["money, first look repeated"]=money(z,I,use,"top20",1000,20); O["fills that give us under $5 left out (exchange minimum)"]=money(z,I,use,"top20",1000,20,.5*z.under>=5); O["a tenth of the dollars under our bid"]=money(z,I,use,"top20",1000,20,None,.1)
    O["first 3 s of each minute left out (money still moving)"]=money(z,I,use,"top20",1000,20,z.t%60>3); O["without December 2024, April and May 2024"]=money(z,I,[m for m in use if m not in("2024-12","2024-04","2024-05")],"top20",1000,20)
    s=np.minimum(50,.5*z.under)*z.net*z.top20; O["share of the dollars from the best 5 and 20 fills"]=[round(float(s.nlargest(k).sum()/s.sum()),2) for k in(5,20)]; dd=s.groupby(z.day).sum(); O["share from the best 5 and 10 days"]=[round(float(dd.nlargest(k).sum()/dd.sum()),2) for k in(5,10)]
    pp=s.groupby(z.pair).sum(); O["share from the best 5 pairs"]=round(float(pp.nlargest(5).sum()/pp.sum()),2); O["pairs with a fill"]=int((s!=0).groupby(z.pair).any().sum())
    # at how many places at once do we hold coins? fills within 10 s of each other, all eligible pairs / the 20
    for c,k in (("all",slice(None)),("top20",z.top20)): t=np.sort(z[k].t.values) if c=="top20" else np.sort(z.t.values); O["most fills within 10 s, "+c]=int(max(np.searchsorted(t,a+10)-np.searchsorted(t,a) for a in t))
    # one quote currency only: no moving of money between quote coins
    def single(quotes,Ns=((1000,20),(10000,20),(1000,10))):
        Z=[]; J=[]
        for m in use:
            nm,X,live,br=feats(m); k=np.array([any(p.endswith(q) for q in quotes) and not (quotes==["USDC"] and p.endswith("FDUSD")) for p in nm]); S=np.where(live&k[:,None],X["r60"]*X["dev1d"],-np.inf); n=float((live&k[:,None])[:,1440:].sum(0).mean()); g=z[z.m==m].copy(); i,j=at(g,nm,m); ok=(i>=0)&(j>=1440)&(j<S.shape[1]); J.append(dict(m=m,pairs=n,days=S.shape[1]/1440-1))
            for N in {b for _,b in Ns}: c=np.maximum(np.partition(S,-N,axis=0)[-N],1e-12); a=np.zeros(len(g),bool); a[ok]=S[i[ok],j[ok]]>=c[j[ok]]; g[f"s{N}"]=a
            Z.append(g)
        Z=pd.concat(Z); J=pd.DataFrame(J).set_index("m"); u=J.index[J.pairs>=20]; return {"mean pairs":round(float(J.pairs[u].mean())),"first month":u[0] if len(u) else None,**{f"W={W} N={N}":money(Z,J,u,f"s{N}",W,N) for W,N in Ns}}
    O["USDC pairs only"]=single(["USDC"]); O["FDUSD pairs only"]=single(["FDUSD"])
    json.dump(O,open("../out/attack.json","w"),indent=1,default=float); [print(k,json.dumps(v,default=float)) for k,v in O.items()]
