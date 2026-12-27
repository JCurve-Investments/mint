from ana import *
pd.set_option('display.width',250,'display.max_columns',60)
def m_(x): x=np.asarray(x,float); return f'{x.mean():.2f} ({x.std()/len(x)**.5:.2f})'
R=[];Q=[]
for w,p in[(w,p) for w in'ABC' for p in(.05,.1,.2,.4)]:
    D,_,_=load(w,p)
    for k,n in enumerate(('trend','reversal','decline','sideways')):
        x=D[D.k==k]; r=dict(world=w,p=p,future=n,mint=m_(x.mint),median=round(x.mint.median(),2))
        for c in(.6,.75,.9):
            t=x[f't{c}'].fillna(1e9); q=lambda a:np.nan if a>1e8 else a
            r|={f'days{c}':q(t.median()),f'never{c}':round((t>1e8).mean(),2),f'wrong{c}':round(x[f'wrong{c}'].mean(),2),f'mint_by{c}':m_(x[f'm{c}'])}
        R.append(r)
    f=lambda col:-(np.asarray(D[col]).reshape(-1,4)[:,1:]@FM); M=f('mint'); N=len(M); pure=f('pure'); a={'total loss':M}
    for c in(.75,.9): a[f'before the {c:.0%} call']=f(f'pure{c}'); a[f'after the {c:.0%} call']=pure-a[f'before the {c:.0%} call']
    a|={'costs':f('gross')*0-(-f('mint')+f('gross'))*-1}
    a['costs']=M-f('gross')
    c1,c2,c3,c4=[f(f'ch{j}') for j in(1,2,3,4)]; g=f('gross')
    a['band 1']=c1-pure; a['200-day 1']=c2-c1; a['brake 1']=g-c2; a['brake 2']=c3-pure; a['200-day 2']=c4-c3; a['band 2']=g-c4
    Q.append(dict(world=w,p=p)|{k:m_(v) for k,v in a.items()})
R=pd.DataFrame(R); R.to_csv('out/futures.csv',index=False); print(R[R.p==.2].to_string()); Q=pd.DataFrame(Q); Q.to_csv('out/loss_split.csv',index=False); print(Q.set_index(['world','p']).T.to_string())
# world N
D=pd.read_pickle('/tmp/pg_info/N_0.1.pkl'); mv=D.move/1.; 
z=D.move.rank(pct=True)>.9; print('N: great = move over',round(D.move[z].min(),1),'%')
L=[]
for nm in('mint','f1','f1h','f1d','wait3','wait7','wait14'):
    x=D[nm]; c=D[nm+'_c']; g=x+c; G=x[z].mean(); F=x[~z].mean(); sc=G/D.mint[z].mean(); s=lambda i:D[nm].values[i][~z.values[i]].mean()-D.mint.values[i][~z.values[i]].mean()*D[nm].values[i][z.values[i]].mean()/D.mint.values[i][z.values[i]].mean()
    i=np.arange(len(D)); sw=lambda i:x.values[i].mean()*(D.mint_s.values[i].mean()/D[nm+'_s'].values[i].mean())**.5-D.mint.values[i].mean()
    L.append(dict(rule=nm,gross=m_(g),net=m_(x),cost=round(c.mean(),2),trend=round(G,2),false=round(F,2),kept=round(sc,2),saved=f'{s(i):.3f} ({boot(s,len(D)):.3f})',equal_swing=f'{sw(i):.3f} ({boot(sw,len(D)):.3f})'))
L=pd.DataFrame(L); L.to_csv('out/world_N.csv',index=False); print(L.to_string())
