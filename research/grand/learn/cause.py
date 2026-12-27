"""Which cause? placebo clues, hindsight ceiling, planted clues (steady: is it found; changing: would the adaptive learner have won)."""
import sys; sys.path.insert(0,'/home/user/w/r/research/grand/learn'); from targets import *; import adapt
z=load(); O={}; T,N,K=z['X'].shape; yrs=z['date'].year.values; t0=int(np.argmax(yrs>=2005)); X,y,ok=view(z,'B')
o,l=books(z); C=np.corrcoef([o[n] for n in TG]); O['book_correlations']=[round(float(C[np.triu_indices(6,1)].min()),2),round(float(np.median(C[np.triu_indices(6,1)])),2)]; O['kept_of_perfect']=round(float(sr(o['average'])/sr(o['perfect'])),4)
def shifted(k): q=np.full_like(z['X'],np.nan); q[k:]=z['X'][:T-k]; return q
def ceiling(X,y,m):
    a=X[m]; b=np.clip(y[m],-3,3); a=a-a.mean(0); b=b-b.mean(); w=np.linalg.lstsq(a,b,rcond=None)[0]; return float(1-((b-a@w)**2).sum()/(b**2).sum())
S=[12*j+r for j in range(2,14) for r in (0,5)]; pl=[]; cl=[]; ln=[]
for k in S:
    q=shifted(k); XX,yy,o2=view(z,'B',q); te=~z['train']; m=o2&te; m[:t0]=False; cl.append(ceiling(XX,yy,m)); a,b=books(z,X=q); pl.append(float(sr(a['average']))); ln.append(b[TG[1]][0])
m=ok&~z['train']; m[:t0]=False; r2=ceiling(X,y,m); d=r2-np.mean(cl)
O['placebo']=dict(n=len(S),average_book_sharpe=[round(np.mean(pl),3),round(np.std(pl),3)],false_pass=round(float(np.mean([p>1.645*.23 for p in pl])),3),link=[round(np.mean(ln),4),round(np.std(ln),4)],real_rank=round(float(np.mean(np.array(pl)>=sr(o['average']))),3))
O['ceiling']=dict(raw_link=round(r2**.5,4),placebo_link=round(np.mean(cl)**.5,4),net_link=round(max(d,0)**.5,4),placebo_r2_sd=float(np.std(cl)),z=round(d/np.std(cl),2),unexplained_share=round(1-max(d,0),5))
yo=np.where(m,np.clip(y,-3,3),0)
print(json.dumps(O),flush=True)
def clue(g):
    ph=.5**(1/3); e=.3**.5*g.standard_normal((T,1))+.7**.5*g.standard_normal((T,N)); x=np.zeros((T,N)); x[0]=e[0]
    for t in range(1,T): x[t]=ph*x[t-1]+(1-ph*ph)**.5*e[t]
    x=np.where(ok,x,np.nan); return x-np.nanmean(x,1,keepdims=True)
O['planted']={}
base,_=books(z,which=[1]); b0=base[TG[1]]
for ln_ in (.01,.02,.03,.05,.07):
    f=[]
    for i in range(10):
        g=np.random.default_rng([31,i]); x=clue(g); sd=np.nanstd(x); yy=y+ln_/sd*np.nan_to_num(x)*1.0; X9=np.concatenate([z['X'],np.where(ok,x/sd,np.nan)[...,None]],2)
        F,q,live,s,t=forecasts(z,'B',X=X9,which=[1],y=yy); b=pay(z,rule(F[1]),q,live,'B')[t:]; tr=pay(z,rule(x/sd),q,live,'B')[t:]; F0,_,_,_,_=forecasts(z,'B',which=[1],y=yy); b1=pay(z,rule(F0[1]),q,live,'B')[t:]
        f.append([stats(b)['p']<.05,sr(b),sr(tr),diff(b,b1)[0]['p']<.05,link(F[1][t:],q[t:],live[t:])[0]])
    f=np.array(f,float); O['planted'][str(ln_)]=dict(found=f[:,0].mean(),sharpe=round(f[:,1].mean(),2),clue_alone_known=round(f[:,2].mean(),2),kept=round(f[:,1].mean()/f[:,2].mean(),2),beats_book_without_it=f[:,3].mean(),link=round(f[:,4].mean(),4)); print(ln_,O['planted'][str(ln_)],flush=True)
O['planted_reversal_2015']={}
for ln_ in (.02,.03,.05,.07):
    f=[]
    for i in range(10):
        g=np.random.default_rng([32,i]); x=clue(g); sd=np.nanstd(x); sg=np.where(yrs<2015,1.,-1.)[:,None]; X9=np.concatenate([z['X'],np.where(ok,x/sd,np.nan)[...,None]],2)
        r,_,_=adapt.table(z,y=y+ln_/sd*np.nan_to_num(x)*sg,X=X9); a=r['detector']; e=r['expanding']; f.append([a['gap']['gap'],a['gap']['p']<.05,e['gap']['gap'],r['forget']['gap']['gap']])
    f=np.array(f,float).mean(0).round(3).tolist(); O['planted_reversal_2015'][str(ln_)]=dict(detector_gap=f[0],found=f[1],expanding_gap=f[2],forget_gap=f[3]); print('reversal',ln_,f,flush=True)
json.dump(O,open(R+'cause.json','w'),indent=1)
