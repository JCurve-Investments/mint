"""XRP: exchange-like accounts and deliveries to them, past only. No prices here. usage: xrp_build.py floor lot rate out [last_day]"""
import numpy as np,sys,os,datetime as dt
fl,lot,rate,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; last=sys.argv[5] if len(sys.argv)>5 else '2025-06-30' # fl: smallest payment counted for the hub rule; lot: smallest lot
d0=dt.date(2013,1,2);N=(dt.date.fromisoformat(last)-d0).days+1;D=[str(d0+dt.timedelta(i)) for i in range(N)]
ID={};I=np.zeros(4_000_000);O=np.zeros(4_000_000);hub=np.zeros(4_000_000,bool)
E=lot*np.array([1,2,4,8,16,32,90,1000,1e9]) # lot edges; 1..8 floors = small
R=np.zeros((N,30));miss=[]
def ids(a):
    u,i=np.unique(a,return_inverse=True); return np.array([ID.setdefault(int(x),len(ID)) for x in u],dtype=np.int64)[i] if len(u) else np.zeros(0,np.int64)
for n,d in enumerate(D):
    p=f'/tmp/who2/xrp/{d}.npz'; z=np.load(p); k=len(ID);I[:k]*=29/30;O[:k]*=29/30
    if len(z['v'])==0: miss.append(d);continue
    allp=z['y']==b'direct_payme'; m=allp&(z['v']>=fl)&(z['f']!=z['t']); v=z['v'][m];f=ids(z['f'][m]);t=ids(z['t'][m])
    R[n,20]=allp.sum();R[n,21]=m.sum();R[n,22]=v.sum()
    a=hub[t]&(v>=lot); c=np.digitize(v[a],E)-1; R[n,0:8]=np.bincount(c,v[a],8)[:8]; R[n,8:16]=np.bincount(c,minlength=8)[:8]
    o=hub[f]&(v>=lot); c=np.digitize(v[o],E)-1; R[n,24:30]=[v[o][c<3].sum(),(c<3).sum(),v[o].sum(),0,0,0]; q=a&~o; R[n,18]=v[q][np.digitize(v[q],E)<=3].sum(); R[n,27]=v[a&o].sum()
    I[:len(ID)]+=np.bincount(t,minlength=len(ID))/30;O[:len(ID)]+=np.bincount(f,minlength=len(ID))/30
    hub[:len(ID)]=(I[:len(ID)]>=rate)&(O[:len(ID)]>=rate);R[n,16]=hub.sum();R[n,17]=(np.bincount(t[a],v[a]).max()/max(v[a].sum(),1)) if a.any() else 0
np.savez(out,D=np.array(D),R=R);print('accounts',len(ID),'empty days',len(miss),miss[:12])
