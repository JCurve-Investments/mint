from links import *; import time,sys
D=dev(); t0=time.time(); f=W+'d3s.pkl'
if not os.path.exists(f):
    Q={}
    for m,M in D.items():
        if len(M['p'])<(1400 if M['kind']=='coin' else 2500): continue
        try: O,l=series(M)
        except Exception as e: print(m,repr(e)); continue
        if l.sum()>500: Q[m]=(M['kind'],O.astype(np.float32),l)
    pickle.dump(Q,open(f,'wb'))
Q=pickle.load(open(f,'rb')); nm=list(Q); kd=[Q[m][0] for m in nm]; print(len(nm),pd.Series(kd).value_counts().to_dict(),round(time.time()-t0),flush=True); A=np.array([Q[m][1] for m in nm]); LV=np.array([Q[m][2] for m in nm])
def book(B,hl=120,sh=.5,freeze=-1,lag=0,line=.1,cm=1.,norm=0): a=A[B].astype(np.float64); return run(a[:,0],a[:,1],a[:,2],a[:,3],a[:,4],LV[B],float(hl),sh,freeze,lag,line,cm,norm)[0]
def gain(x,y,i0):
    f=10/261**.5; x,y=x[i0:],y[i0:]; d=(x/x.std()-y/y.std())*f; return np.bincount(CP[i0:],d,minlength=NH),np.bincount(CP[i0:],minlength=NH)/261
def est(Gs):
    d=np.sum([g[0] for g in Gs],0); y=np.sum([g[1] for g in Gs],0); g=d.sum()/y.sum(); e=(d-g*y)/y.sum(); m=(y>0).sum(); return g,(e**2).sum()**.5*(m/(m-1))**.5
if __name__=='__main__':
    BK={'mixed 12':draw(kd,nm,LV,60,12,1)}
    for k in FAM: I=[i for i in range(len(nm)) if kd[i]==k]; BK[k+' 12']=[np.array(I)[b] for b in draw([k]*len(I),I,LV,40,12,2)]
    for lab,B in BK.items():
        R={}
        for b in B:
            st=(LV[b].sum(0)>=3); i0=int(np.argmax(st))+522; 
            base=book(b,freeze=0); frz={h:book(b,hl=100000,sh=.5,freeze=500) for h in(0,)}[0]
            R.setdefault('frozen links - none',[]).append(gain(frz[0]-frz[1],base[0]-base[1],i0))
            for hl,sh in((60,.5),(120,.5),(250,.5),(500,.5),(250,.2),(250,.8)):
                o=book(b,hl,sh); R.setdefault(f'learn {hl} {sh} - none',[]).append(gain(o[0]-o[1],base[0]-base[1],i0)); R.setdefault(f'learn {hl} {sh} - frozen',[]).append(gain(o[0]-o[1],frz[0]-frz[1],i0))
            R.setdefault('level none',[]).append((np.bincount(CP[i0:],((base[0]-base[1])/(base[0]-base[1])[i0:].std())[i0:]*10/261**.5,minlength=NH),np.bincount(CP[i0:],minlength=NH)/261))
        print('\n==',lab,len(B),'books',round(time.time()-t0)); [print(f'   {k:26s} %+.3f (%.3f)'%est(v)) for k,v in R.items()]; sys.stdout.flush()
