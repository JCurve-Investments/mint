from lib import *
r=pd.read_csv('my_flows.csv',index_col=0,parse_dates=True)
S=lambda p,b=(0,1,2):r[[p+str(x) for x in b]].sum(axis=1)
T=W(obm('spent_value_ge365d_btc.csv'));D=W(S('del'));M=W(S('mov'));L=W(S('late'))
for w in('13-18','19-25','all'):
  for h in(1,5,20):
    d=prep(dict(T=T,D=D,M=M),h,w);p=[(0,[]),(1,[]),(2,[]),(1,[2]),(2,[1])];e,a,b,n=link(d,['T','D','M'],p,comb=[[0,1,-1,0,0],[0,0,0,1,-1]])
    print(w,'h',h,n,' | '.join(f'{k} {x:+.3f} ({y:.3f}/{z:.3f})' for k,x,y,z in zip(['T5','DEL','MOV','DEL|M','MOV|D','DEL-MOV','diff|'],e,a,b)))
for w in('13-18','19-25','all'):
  q=dict(D3=W(S('del',(1,2))),M3=W(S('mov',(1,2))),D5=W(S('del',(2,))),M5=W(S('mov',(2,))),L=L)
  for h in(1,5,20):
    out=[]
    for ks in(['D3','M3'],['D5','M5'],['L']):
        d=prep({k:q[k] for k in ks},h,w);pr=[(i,[]) for i in range(len(ks))]+([(0,[1]),(1,[0])] if len(ks)>1 else []);e,a,b,n=link(d,ks,pr,nb=800);out+=[f'{k} {x:+.3f} ({y:.3f}/{z:.3f}) n{n}' for k,x,y,z in zip(ks+[ks[0]+'|M','M|'+ks[0]],e,a,b)]
    print(w,'h',h,' | '.join(out))
# size of a missed effect, % price per swing of DEL clue
for w in('13-18','19-25','all'):
    d=prep(dict(D=D,M=M),5,w);X=np.column_stack([np.ones(len(d)),d.D,d.M,d.m,d.y]);y=d.r.values*100;B=np.linalg.lstsq(X,y,rcond=None)[0];g=np.random.default_rng(3);z=[]
    for _ in range(600):
        ix=((g.integers(0,len(d),len(d)//60+1)[:,None]+np.arange(60))%len(d)).ravel()[:len(d)];z.append(np.linalg.lstsq(X[ix],y[ix],rcond=None)[0][1]*d.D.std())
    print(w,'5-day pct move per swing of DEL: %.2f (%.2f); 5-day swing %.1f pct; clue sd %.2f'%(B[1]*d.D.std(),np.std(z),y.std(),d.D.std()))
print('no delay / same time (shown)')
for w in('13-18','19-25'):
    for nm,cl,rr in(('first day, no delay',1,lp-lp.shift(1)),('first 5 days, no delay',1,lp.shift(-4)-lp.shift(1)),('same 7 days',0,lp-lp.shift(7))):
        d=pd.DataFrame({'D':D.shift(cl),'M':M.shift(cl),'m':mom.shift(1 if cl else 7),'y':Y.shift(cl),'r':rr})[WIN[w][0]:WIN[w][1]].dropna();e,a,b,n=link(d,['D','M'],[(0,[]),(1,[]),(0,[1]),(1,[0])],nb=800);print(w,nm,' | '.join(f'{k} {x:+.3f} ({max(y,z):.3f})' for k,x,y,z in zip(['DEL','MOV','DEL|M','MOV|D'],e,a,b)))
