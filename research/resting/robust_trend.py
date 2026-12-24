"""RESTING-1 robustness: the trend orders without using the book snapshot for the limit (Kraken candles open at the previous close, and a snapshot could be seconds late)."""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); exec(open(HERE+"/fills.py").read().split("if __name__")[0])
for s in ("PF_XBTUSD","PF_ETHUSD"):
    a,B,A,bl,al=bookg(s);P=grid("trade_"+s,a);c=P["c"];sp=A-B;T=[];O={k:[] for k in("row","free","free_bounce_worst")};F=[]
    for t in range((a//21600+5)*21600,END-21600,21600):
        i=(t-a)//60+1
        if not np.isfinite([B[i-1],A[i-1],A[i],B[i],A[i+30],c[i-1441]]).all():continue
        g=1 if c[i-1]>c[i-1441] else -1;T.append(t);h=sp[i-1]/2
        def go(lim,now,end):
            w=P["l"][i:i+30]<lim if g>0 else P["h"][i:i+30]>lim;f=w.any();return 1e4*g*(now-(lim if f else end))/now+3*f,f
        x,f=go(B[i] if g>0 else A[i],A[i] if g>0 else B[i],A[i+30] if g>0 else B[i+30]);O["row"].append(x)
        x,f=go(c[i-1]-g*h,c[i-1]+g*h,c[i+29]+g*sp[i+29]/2);O["free"].append(x);F.append(f)
        # last trade taken as the far side already: limit a full gap away, immediate order pays the last trade
        x,f=go(c[i-1]-g*2*h,c[i-1],c[i+29]);O["free_bounce_worst"].append(x)
    for k,v in O.items():print(s,k,{q:round(float(w),3) for q,w in blk(v,np.array(T)).items() if q in("value","se","n")},np.mean(F))
    m=(A+B)/2; k=slice(5,-5); o=pd.read_parquet(f"{W}/trade_{s}.parquet").set_index("t").o.reindex(np.arange(a,END,60)).values
    print("row t vs close t-1",np.nanmedian(np.abs(m[1:]/c[:-1]-1))*1e4,"vs open t",np.nanmedian(np.abs(m/o-1))*1e4, "vs lagged open/close ratio; median half spread",np.nanmedian(sp/m)*5e3)
