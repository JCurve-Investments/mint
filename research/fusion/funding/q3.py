from lib import *
I=targets(M); h0,L0,_=hedge(M,I); w=win('2020-01-01'); w5=win('2015-10-01'); fu,W,G=funds(M,I); l=L0.iloc[:-1]; E=l.E
cx,ck,D,K,g,T=[(l[c]/E).values for c in('cx','ck','D','K','G','T')]; q=(l.q/E).values
def r3(x): return ' / '.join(f'{100*z:.1f}' for z in(x[w5].mean(),np.quantile(x[w5],.95),x[w5].max()))
ex=np.maximum(cx/2+D/2,0)+K/3; ec=K/3; one=np.maximum(cx+D,0)+K
print('mean/95/max, one of the two hedge exchanges holds',r3(ex),'| if only one exchange',r3(one),'| crash-only venue',r3(ec))
pq=plain(M,I)[1]; pB,pK=pq.B.values,pq.K.values
F={'Full Trend':(np.maximum(cx+D,0),K,ck,g),'Two homes':(np.maximum(cx+D,0)/2,K,ck/2+.5*W,.5*g+.5*G),'All funds + crash orders':(0*K,K,W,G),'All funds, no crash orders':(0*K,0*K,W,G),'Plain coins at 2 exchanges':(pB,pK,0*K,g)}
rows=[]
for n,(H,k,cf,gd) in F.items():
    a=H/2+k/3; b=k/3; br=1-H-k; joint=np.maximum(H/2+(.5*.5*-q*(1 if n=='Full Trend' else .5) -.25*(l.cx/E).values*(1 if n=='Full Trend' else .5) if n in('Full Trend','Two homes') else -.25*H),0)+k/3
    m=lambda x:100*x[w5].mean(); e=(2*m(a)+m(b)) if H.any() else 3*m(b)
    rows.append((n,m(a),100*a[w5].max(),m(H+k),100*(H+k)[w5].max(),m(joint),100*joint[w5].max(),m(cf),100*cf[w5].max(),m(gd),100*gd[w5].max(),m(br),100*br[w5].max())+tuple(p*e*f for f in(.5,1) for p in(.005,.01,.03)))
R=pd.DataFrame(rows,columns='form ex_mean ex_max allex_mean allex_max after_-50%_mean after_-50%_max coinfund_mean coinfund_max gold_mean gold_max broker_mean broker_max half.5% half1% half3% all.5% all1% all3%'.split()); R.to_csv(OUTF+'q3_exposure.csv',index=False,float_format='%.3f'); pd.set_option('display.width',260,'display.max_columns',30); print(R.round(2).to_string())
s=np.flatnonzero((RD>='2016-01-01')&(RD<='2024-06-01')); S=s[np.linspace(0,len(s)-1,50).astype(int)]; out=[]
for lost in(.5,1.):
  for both in(0,1):
    for d in S:
        n=2 if both else 1; k=lost*n/3
        h,L,_=hedge(M,I,ev=24*d+12,phi=min(lost*n/2,.989),PQ=n/2,evK=k)
        f=fu.copy(); f[d]-=k*.1
        for nme,x,y in(('Full Trend',h,h0),('Two homes',(h+f)/2,(h0+fu)/2),('All funds',f,fu)):
            c=lambda a:np.prod(1+a); out.append((lost,both,nme,100*(c(x[d:d+2])/c(y[d:d+2])-1),100*(c(x[d:d+90])/c(y[d:d+90])-1),100*(c(x[d:d+2])-1)))
O=pd.DataFrame(out,columns='lost both form two_days days90 account2'.split()); O.to_csv(OUTF+'q3_reruns.csv',index=False,float_format='%.3f'); print(O.groupby(['lost','both','form'],sort=False).agg(m2=('two_days','mean'),w2=('two_days','min'),m90=('days90','mean'),w90=('days90','min')).round(1).to_string())
