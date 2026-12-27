"""Every contract-hour in which rule N could set a bid, with features known at the hour, and the fill if any. Same rule as eng.run; adds the volume of the first second (vs)."""
import numpy as np,pandas as pd,sys
from numba import njit
import eng
RUN=eng.MY
@njit
def panel(g,ts,p,n,y,nd,DIST):
    N=len(g);cap=4_000_000;O=np.empty((cap,26),np.float64);m=0;i=0
    while i<N:
        j=i
        while j<N and g[j]==g[i]: j+=1
        end=nd[g[i]]+18*3600.;h=np.floor(ts[i]/3600)*3600+3600;k=i;oc=np.empty(j-i);ot=np.empty(j-i);no=0;lo=i;l1=i;lY=np.nan;lN=np.nan;vol=0.;olo=0
        while h+3600<=end+1e-6:
            while k<j and ts[k]<h:
                if k>i and y[k]==y[k-1] and ts[k]-ts[k-1]<=1.: oc[no-1]=p[k];ot[no-1]=ts[k]
                else: oc[no]=p[k];ot[no]=ts[k];no+=1
                if y[k]: lY=p[k]
                else: lN=p[k]
                vol+=n[k];k+=1
            if ts[k-1]<h-86400.:
                if k>=j: break
                h=np.floor(ts[k]/3600)*3600+3600;continue
            while ts[lo]<h-86400.: vol-=n[lo];lo+=1
            while l1<k and ts[l1]<h-3600.: l1+=1
            while olo<no and ot[olo]<h-86400.: olo+=1
            med=np.median(oc[max(0,no-5):no]);last=p[k-1];fair=min(100-med,100-last);bid=np.floor(fair-DIST+1e-9)
            hi=p[lo:k].max();lw=p[lo:k].min();p1=p[l1-1] if l1>i else p[i]
            r=O[m];r[:]=np.nan;r[0]=g[i];r[1]=h;r[2]=bid;r[3]=fair;r[4]=last;r[5]=med;r[6]=p1;r[7]=no-olo;r[8]=vol;r[9]=hi-lw;r[10]=(h-ts[k-1])/3600;r[11]=(h-ts[i])/3600;r[12]=lY-lN;r[13]=(end-h)/3600;r[14]=0
            c1=0;u1=0.
            for q in range(l1,k):
                c1+=1;u1+=n[q]
            r[15]=c1;r[16]=u1
            if bid>=1:
                q=k;f=-1
                while q<j and ts[q]<h+3600:
                    if ts[q]>=h+1 and y[q] and 100-p[q]<bid-1e-9: f=q;break
                    q+=1
                if f>=0:
                    r[14]=1;t0=ts[f];r[17]=t0;r[18]=p[f];z=f-1
                    while z>i and y[z] and ts[z+1]-ts[z]<=1.: z-=1
                    r[19]=p[z] if z>=i else last;v0=0.;v1=0.;vh=0.;r60=1e9;v5=0.
                    while q<j and ts[q]<t0+3600:
                        if y[q] and 100-p[q]<bid-1e-9:
                            if ts[q]<t0+1.: v0+=n[q]
                            if ts[q]<t0+5.: v5+=n[q]
                            if ts[q]<t0+60 and ts[q]<h+3600: v1+=n[q]
                            if ts[q]<h+3600: vh+=n[q]
                        r60=min(r60,p[q]);q+=1
                    r[20]=v0;r[21]=v5;r[22]=v1;r[23]=vh;r[24]=r60
            m+=1
            if m>=cap: return O[:m]
            h+=3600
        i=j
    return O[:m]
CO='g h bid fair last med p1 no24 vol24 rng since age spr toend fill n1 u1 t0 px pre vs v5 v1 vh r60 zz'.split()
def sib(d,event):
    """largest move of another contract of the event in the last hour, number of others, sum of last prices of the event"""
    d['ev']=pd.factorize(event)[0];d['mv']=(d['last']-d.p1).abs();d=d.sort_values(['ev','h','mv'],ascending=[True,True,False]);G=d.groupby(['ev','h'],sort=False)
    r=G.cumcount().values;mx=G.mv.transform('first').values;sec=G.mv.transform(lambda x:x.iloc[1] if len(x)>1 else 0.).values if False else None
    k=d.ev.values.astype('i8')*10**10+d.h.values.astype('i8');s2=pd.Series(d.mv.values[r==1],index=k[r==1]);d['smv']=np.where(r==0,s2.reindex(k).fillna(0).values,mx);d['nsib']=G.mv.transform('size').values-1;d['sump']=G['last'].transform('sum').values
    return d.sort_index()
if __name__=='__main__':
    w=sys.argv[1]
    if w=='kalshi':
        T,inv=eng.tape();T=list(T);nd=T[5]
        O=panel(*T[:5],nd,float(sys.argv[2]) if len(sys.argv)>2 else 40.);d=pd.DataFrame(O.astype('f8'),columns=CO).drop(columns='zz');M=eng.MK.set_index('ticker');names=pd.Series(inv);ev=names.map(M.event).fillna(names.str.rsplit('-',n=1).str[0]).values;gi=d.g.astype(int).values;d=sib(d,ev[gi]);d['cat']=pd.Categorical(names.map(eng.R.cat).values[gi]);d['series']=pd.Categorical(names.str.split('-').str[0].str.replace('^KX','',regex=True).values[gi]);d['event']=pd.Categorical(ev[gi])
        v=pd.to_numeric(names.map(M.value),errors='coerce');v=v.where(v.notna(),names.map(M.result).map({'yes':1.,'no':0.}));d['v']=v.values[gi];d['close']=names.map(M.close).values[gi]
        b=d.bid/100;d['fee']=np.where(d.h>=1743465600,1.75*b*(1-b),0);d['pnl']=100*(1-d.v)-d.bid-d.fee;print(len(d),'fills',int(d.fill.sum()),'bids',int((d.bid>=1).sum()));d.to_parquet(RUN+f"panel_kalshi{sys.argv[2] if len(sys.argv)>2 else ''}.parquet")
