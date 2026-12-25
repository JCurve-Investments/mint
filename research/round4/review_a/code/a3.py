"""Claim 1 on MINT's real days, every weekly start. Weekly-check floor (band 5 points) and 6-hourly floor. Rival sizes fixed by the simulator."""
from sim import *
P,n,n20,_=pools(); p=P['MINT']; D=build(1.,goldk='gld'); k0=D['days']>='2015-10-01'; days=D['days'][k0]; T=D['T'][k0]
def path(i0,i1,kind,par,every,band,p=p):
    e=p['e'][4*i0:4*i1]; b=len(e); T_=T[i0:i1].mean()*36500    # T-bills of the window, constant inside it
    return run(e,p['risk'][4*i0:4*i1]*0,p['cost'][4*i0:4*i1],p['b'][4*i0:4*i1],p['low'][4*i0:4*i1],np.zeros((1,1),np.int64),b,np.zeros(1),np.zeros(1),T_,kind,np.array(list(par)+[0.],float),0.,0.,0.,0.,True,every,7,band,1.)[0]
ks=np.arange(.02,1.001,.02); O={}
for nm,Pk in (('MINT','MINT'),('GROWTH trend and crash','GROWTH')):
  pp=P[Pk]
  for win in('to June 2025','three years'):
    st=np.arange(0,n-(365 if win=='to June 2025' else 1095),7); Rr=[]
    for i in st:
        j=n if win=='to June 2025' else i+1095; y=(j-i)/365; f=path(i,j,1,(.1,5.5),4,.05,pp); C=np.array([path(i,j,0,(k,),4,.02,pp)[:4] for k in ks]); g=lambda z:100*(np.exp(z/y)-1)
        c28,c36=C[13],C[17]; m=C[np.argmin(abs(C[:,1]-f[1]))]; Rr.append([g(f[0]),100*f[1],100*f[2],g(c28[0]),100*c28[1],g(c36[0]),100*c36[1],g(m[0]) if C[-1,1]>=f[1] else np.nan,f[4],f[5],100*f[3]])
    Rr=np.array(Rr); d1=Rr[:,0]-Rr[:,3]; d2=Rr[:,0]-Rr[:,5]; d3=Rr[:,0]-Rr[:,7]; nb=max(2,(n/1095))
    o=dict(starts=len(st),floor=float(Rr[:,0].mean()),fall_mid=float(np.median(Rr[:,1])),fall_worst=float(Rr[:,1].max()),inside_worst=float(Rr[:,2].max()),k28=float(Rr[:,3].mean()),k28_fall=[float(np.median(Rr[:,4])),float(Rr[:,4].max())],k36=float(Rr[:,5].mean()),k36_fall=[float(np.median(Rr[:,6])),float(Rr[:,6].max())],gain_same_past_fall=[float(np.nanmean(d3)),float(np.nanmedian(d3)),float(np.nanquantile(d3,.05)),float(np.nanquantile(d3,.95)),float((d3>0).mean())],beats36=float((d2>0).mean()),gain36=float(d2.mean()),beats28=float((d1>0).mean()),stuck=float(Rr[:,9].mean()),size=float(Rr[:,8].mean()))
    O[f'{nm}, {win}']=o; print(nm,win,json.dumps(o,default=lambda x:round(x,2)),flush=True)
# paired error over the whole window: 91-day blocks redrawn from real days, no change of level
i=np.random.default_rng(5).integers(0,n-91+1,(1000,n//91))*4; G=lambda kind,par:run(p['e'],p['risk']*0,p['cost'],p['b'],p['low'],i,364,np.zeros(1000),np.zeros(1000),2.03,kind,np.array(list(par)+[0.],float),0.,0.,0.,0.,False,4,7,.05,1.)
f=G(1,(.1,5.5)); C=[G(0,(k,)) for k in ks]; Y=n//91*91/365; F=np.array([c[:,1] for c in C]); L=np.array([c[:,0] for c in C]); a=np.abs(F-f[:,1]).argmin(0); d=100*(np.exp(f[:,0]/Y)-np.exp(L[a,np.arange(1000)]/Y)); O['block error of gain at same realised fall']=[float(d.mean()),float(d.std()),float((d<0).mean())]; print(O['block error of gain at same realised fall'])
json.dump(O,open(OUT+'a3_real_starts.json','w'),indent=1)
