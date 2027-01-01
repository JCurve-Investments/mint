import sys; sys.dont_write_bytecode=True
import subprocess,re,pandas as pd,numpy as np,os,sys,time,urllib.request,threading,queue
O='/tmp/devil/cnday'; os.makedirs(O,exist_ok=True); B='https://huggingface.co/datasets/dwjoeikr/cn-futures-ticks/resolve/main/'
f=pd.read_parquet('/tmp/devil/session_files.parquet'); a,z=int(sys.argv[1]),int(sys.argv[2]); assert z<20250701
f=f[(f.trading_day>=a)&(f.trading_day<=z)]; todo=[(t,p) for t,p in zip(f.trading_day,f.path) if not os.path.exists(f'{O}/{t}.parquet')]; q=queue.Queue(3)
def dl():
    for t,p in todo:
        x=f'/tmp/devil/t_{t}.parquet'
        for k in range(40):
            c=subprocess.run(['curl','-sL','-m','170','-D',x+'.h','-w','%{http_code}','-o',x,B+p],capture_output=True,text=True).stdout
            h=open(x+'.h').read().lower(); os.remove(x+'.h')
            if c=='200': time.sleep(.5); break
            w=re.search(r'retry-after: (\d+)',h); w=int(w.group(1))+2 if w else 60; print(t,k,c,'wait',w,flush=True); time.sleep(w)   # the site's own waiting time is kept
        else: continue
        q.put((t,x))
    q.put(None)
threading.Thread(target=dl,daemon=True).start(); C=['contract','last','volume','oi','bid1','ask1']
def day(x):
    d=pd.read_parquet(x,columns=['venue','seq']+C); c=pd.factorize(d.venue.astype(str)+'.'+d.contract.astype(str)); k,nm=c; s=d.seq.values; o=np.lexsort((s,k)) if ((np.diff(k)<0).any() or ((np.diff(s)<=0)&(np.diff(k)==0)).any()) else None
    v={n:d[n].values.astype(float) for n in C[1:]}
    if o is not None: k=k[o]; v={n:w[o] for n,w in v.items()}
    st=np.r_[True,k[1:]!=k[:-1]]; i=np.flatnonzero(st); e=np.r_[i[1:],len(k)]-1; last,vol,bid,ask=v['last'],v['volume'],v['bid1'],v['ask1']; mid=(bid+ask)/2; pm,pb,pa=[np.r_[np.nan,w[:-1]] for w in(mid,bid,ask)]; pv=np.r_[0,vol[:-1]]
    dv=np.where(st,0,np.maximum(np.nan_to_num(vol-pv),0)); sg=np.where(last>=pa,1.,np.where(last<=pb,-1.,np.nan_to_num(np.sign(last-pm)))); sg[st]=0; R=lambda w: np.add.reduceat(w,i)
    ok=last>0; hi=np.maximum.reduceat(np.where(ok&(dv>0),last,-np.inf),i); lo=np.minimum.reduceat(np.where(ok&(dv>0),last,np.inf),i)
    return pd.DataFrame(dict(c=nm,o=mid[i],cl=last[e],m=mid[e],sp=(ask-bid)[e],hi=hi,lo=lo,v=np.maximum.reduceat(np.nan_to_num(vol),i),oi=v['oi'][e],oi0=v['oi'][i],sv=R(sg*dv),dv=R(dv),n=R(np.ones(len(k)))))
t0=time.time(); n=0
while (g:=q.get()) is not None:
    t,x=g
    try: day(x).to_parquet(f'{O}/{t}.parquet'); n+=1
    except Exception as e: print('BAD',t,e,flush=True)
    os.remove(x)
    if n%50==0: print(t,n,round(time.time()-t0),flush=True)
print('done',n,round(time.time()-t0))
