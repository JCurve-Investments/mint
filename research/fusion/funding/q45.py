from lib import *
P=paths(M); rows=[]; A={}
def bset(n): return eng.cb(n,1000,seed=11)
def compare(x,y,c):
    """x against a smaller y: at the same typical fall (middle of 1,000 re-mixed 5.5-year or 9.7-year pasts) and at the same swing"""
    ix=bset(len(x)); tf=lambda z:np.median(fall(z[ix])); fx=tf(x); g=np.arange(.3,1.31,.05); f=[tf(scaled(y,c,s)) for s in g]; s1=np.interp(fx,f,g); s2=(x-c).std()/(y-c).std(); r=[fx]
    for s in(s1,s2): z=scaled(y,c,s); r+=[s,cagr(x)-cagr(z),(cagr(x[ix])-cagr(z[ix])).std()]
    return r
for fk in('3%','actual','-10%','0%'):
    for a2 in(0,1):
        I=targets(M,a2); h=hedge(M,I,fund=P[fk])[0]; f,_,_=funds(M,I,a2); t,c,m=two(h,f); A[fk,a2]=(h,f,t); print(fk,a2,'evening cost a year',round(c,3),'times',round(m,1))
    for s,s0 in STARTS.items():
        w=win(s0); c=M.ir[w]; y=A[fk,0][0][w]
        for a2 in(0,1):
            for n,x in zip(('Full Trend','All funds','Two homes'),A[fk,a2]):
                rows.append((fk,s,n+(' gentler' if a2 else ''),cagr(x[w]),fall(x[w]),(x[w]-c).std()*36500**.5*10)+tuple(compare(x[w],y,c)))
R=pd.DataFrame(rows,columns='fund start form ret fall swing typ_fall size_fall gain_fall err_fall size_sw gain_sw err_sw'.split()); R['swing']=R.swing; R.to_csv(OUTF+'q4_past.csv',index=False,float_format='%.3f'); pd.set_option('display.width',250); print(R.round(2).to_string())
for a2 in(0,1):
    h,f,_=A['3%',a2]; w=win('2015-10-01'); print('link of daily returns hedge/funds',np.corrcoef(h[w],f[w])[0,1],'monthly',np.corrcoef(*[np.add.reduceat(z[w],np.arange(0,w.sum(),30)) for z in(h,f)])[0,1])
print('----- Q5 rule'); out=[]
for a2 in(0,1):
    I=targets(M,a2); p=plain(M,I)[0]; X=.5*I.wb.reshape(-1,4)[:,0]
    for k,f in P.items():
        h,L,_=hedge(M,I,fund=f); c=np.r_[0,np.cumsum(f)]; j=np.arange(len(f)); b=np.maximum(j-30,0); a=np.where(j>0,(c[j]-c[b])/np.maximum(j-b,1),.03); ok=a>=M.ir*365; on=True; st=np.ones(len(f),bool); y=np.empty(len(f)); n=0
        for d in range(len(f)):
            z=0.
            if RD[d].day==1 and ok[d]!=on: on=bool(ok[d]); z=.0017*abs(.375-X[d]); n+=1
            st[d]=on; y[d]=(h[d] if on else p[d])-z
        S=np.where(a>M.ir*365,.375,.30); h3=hedge(M,I,S=S,fund=f)[0]; h30=hedge(M,I,fund=f,coins=.30)[0]
        for s,s0 in STARTS.items():
            w=win(s0); ix=bset(w.sum()); g=lambda x:(cagr(x[w])-cagr(h[w]),(cagr(x[w][ix])-cagr(h[w][ix])).std()); out.append((a2,k,s,cagr(h[w]),fall(h[w]))+g(y)+(fall(y[w]),100*st[w].mean(),n)+g(h3)+g(h30)+g(p))
O=pd.DataFrame(out,columns='A2 fund start hedge fall rule err rulefall on% switches old_rule e1 always30 e2 plain e3'.split()); O.to_csv(OUTF+'q5_rule.csv',index=False,float_format='%.3f'); print(O.round(2).to_string())
