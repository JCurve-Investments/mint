"""Rule N engine for Round III: own copy of the review's logic with a knowledge lag and a minute-bar fair price (what an hourly job can compute).
Data: review_n/tape_all.npz (all contracts with a day in the name, outside Financials and coins; to June 2025)."""
import sys,numpy as np,pandas as pd
from numba import njit
sys.path.insert(0,'/home/user/w/r/research/grand2/review/ruleN')
import engine as R
RUN='/home/user/w/run/r2/review_n/';MY='/home/user/w/run/r3/bids/'
@njit
def run(g,ts,p,n,y,nd,LASTH,MA,NORD,LB,LAG,MINBAR):
    N=len(g);F=[];i=0;nb=0
    while i<N:
        j=i
        while j<N and g[j]==g[i]: j+=1
        end=nd[g[i]]+LASTH*3600.;h=np.floor(ts[i]/3600)*3600+3600;k=i;oc=np.empty(j-i);no=0
        while h+3600<=end+1e-6:
            cut=h-LAG
            while k<j and ts[k]<cut:
                if MINBAR: same=k>i and np.floor(ts[k]/60)==np.floor(ts[k-1]/60)
                else: same=k>i and y[k]==y[k-1] and ts[k]-ts[k-1]<=1.
                if same: oc[no-1]=p[k]
                else: oc[no]=p[k];no+=1
                k+=1
            if k==i: h+=3600;continue
            if ts[k-1]<cut-LB*3600:
                if k>=j: break
                h=max(h+3600,np.floor(ts[k]/3600)*3600);continue
            med=np.median(oc[max(0,no-NORD):no]);last=p[k-1];fair=min(100-med,100-last);bid=np.floor(fair-MA+1e-9)
            if bid>=1:
                nb+=1;q=k;f=-1
                while q<j and ts[q]<h+3600:
                    if ts[q]>=h+1 and y[q] and 100-p[q]<bid-1e-9: f=q;break
                    q+=1
                if f>=0:
                    t0=ts[f];v1=0.;vh=0.;q=f;z=f-1;ex=0.;a=k
                    while z>i and y[z] and ts[z+1]-ts[z]<=1.: z-=1
                    pre=p[z] if z>=i else last;r1=1e9;r60=1e9
                    while a<f:
                        if ts[a]>=h+1 and y[a] and abs(100-p[a]-bid)<1e-9: ex+=n[a]
                        a+=1
                    while q<j and ts[q]<t0+3600:
                        if y[q] and 100-p[q]<bid-1e-9:
                            if ts[q]<h+3600: vh+=n[q]
                            if ts[q]<t0+60 and ts[q]<h+3600: v1+=n[q]
                        if ts[q]<t0+60: r1=min(r1,p[q])
                        r60=min(r60,p[q]);q+=1
                    F.append((float(g[i]),h,t0,bid,fair,last,p[f],v1,vh,ex,pre,r1,r60,ts[k-1]))
            h+=3600
        i=j
    return np.array(F),nb
FC='g h t0 bid fair last px v1 vh ex pre r1 r60 known'.split()
def tape():
    z=np.load(RUN+'tape_all.npz');return [z[k] for k in('g','ts','p','n','y','nd')],pd.read_parquet(RUN+'inv_all.parquet').t.values
def finish(F,inv,nd):
    f=pd.DataFrame(F,columns=FC);f['ticker']=inv[f.g.astype(int)];f['t']=pd.to_datetime(f.t0,unit='s')
    f=f.merge(MK,on='ticker',how='left');f['cat']=f.ticker.map(R.cat);f['series']=f.ticker.str.split('-').str[0].str.replace('^KX','',regex=True)
    f['v']=pd.to_numeric(f.value,errors='coerce').where(lambda x:x.notna(),f.result.map({'yes':1.,'no':0.}));b=f.bid/100
    f['fee']=np.where(f.t>='2025-04-01',1.75*b*(1-b),0);f['pnl']=(1-f.v)*100-f.bid-f.fee;f['s']=np.minimum(100,f.vh/2);f['fresh']=R.fresh(f.t);f['day']=f.close.dt.date
    f['per']=np.where(f.t<'2024-07-01','A',np.where(f.fresh,'F',np.where(f.t<'2025-01-01','B','C')));return f[f.v.notna()].copy()
MK=R.mk()
def cl(x,g,w=None): return R.cl(x,g,w)
def two(r,w=None):
    a=max(cl(r.pnl,r.day,w),cl(r.pnl,r.event,w),key=lambda z:z[1]);return a
def show(f,lab):
    o=[]
    for P in 'ABCF':
        r=f[f.per==P];a=two(r);b=two(r,r.s);o.append(dict(rule=lab,block=P,n=len(r),ev=r.event.nunique(),eq=round(a[0],2),eq_se=round(a[1],2),size=round(b[0],2),size_se=round(b[1],2),usd=round((r.s*r.pnl).sum()/100)))
    print(pd.DataFrame(o).to_string(index=False,header=lab=='N'),flush=True);return o
if __name__=='__main__':
    import json
    T,inv=tape();nd=T[5];O=[]
    for lab,lag,mb in(('N',0.,False),('N min bars',0.,True),('N min bars lag15',900.,True),('N lag15',900.,False)):
        F,nb=run(*T,18,40.,5,24.,lag,mb);f=finish(F,inv,nd);f.to_parquet(MY+f'f_{lab.replace(" ","_")}.parquet');O+=show(f,lab);print(lab,'bids set',nb)
    json.dump(O,open('out/minute_variant.json','w'),indent=1)
