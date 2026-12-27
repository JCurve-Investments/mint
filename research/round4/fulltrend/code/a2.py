"""Question 2a: Shapley values over 2^9 combinations; 2b: the 200-day rule on Bitcoin, exposure against timing; episodes."""
from base4 import *; from itertools import product; from math import factorial; O={}
M=world(.03); T_=rate(M)
src=open('/home/user/mint/research/grand/review2/engine.py').read().replace('"/tmp/e8/raw/"','"/tmp/e8/raw/r4_fulltrend/tree/"'); assert src.count('idx < .85 * pk')==1; ns={'__name__':'nb'}; exec(compile(src.replace('idx < .85 * pk','idx < 0'),'nb','exec'),ns); wgb=ns['gold_hold']().reindex(M.days).fillna(0).values; print('days on which the gold brake changes the holding',int((np.abs(wgb-M.wg)>1e-9).sum()))
s0,s1=slice(*[int(x) for x in(4*(pd.Timestamp(A)-M.days[0]).days,4*((pd.Timestamp(Z)-M.days[0]).days+1))]),slice(4*(pd.Timestamp(LG)-M.days[0]).days,4*M.n)
PL=['Bitcoin trend','gold trend','smaller Bitcoin size','better timing','crash orders','cheap gold fund','coins as collateral','reset zone','brake']
def shap(sl,a,z):
    V={}; B={(ma,br):W(M,ma=ma,brake=br) for ma in(False,True) for br in(False,True)}; c={br:B[True,br][sl].mean()/B[False,br][sl].mean() for br in(False,True)}
    for x in product((0,1),repeat=9):
        b,g,less,tim,cr,cg,co,zo,br=x; br=bool(br); wb=B[bool(tim),br]*((c[br] if less else 1.) if not tim else (1. if less else 1/c[br]))*b; wg=(M.wg if br else wgb)*g
        r=ret(go(M,wb,wg,crash=.1*cr,gcost=.0005 if cg else .0032,gvs=0. if cg else .02,gfee=.001 if cg else .004,idlemg=0. if co else .125,zn=.02 if zo else 0.,zg=.02 if zo else 0.))[a:z]; V[x]=(36500*float(np.log1p(r).mean()),100*float(mdd(r)),100*float(r.std()*365**.5),100*float(cagr(r)))
    o={}
    for i,n in enumerate(PL):
        t=np.zeros(3); mn=[];
        for x in V:
            if x[i]: continue
            y=x[:i]+(1,)+x[i+1:]; s=sum(x); w=factorial(s)*factorial(8-s)/factorial(9); d=np.array(V[y][:3])-np.array(V[x][:3]); t+=w*d; mn.append(d)
        mn=np.array(mn); full=(1,)*9; last=np.array(V[full][:3])-np.array(V[full[:i]+(0,)+full[i+1:]][:3]); first=np.array(V[(0,)*i+(1,)+(0,)*(8-i)][:3])-np.array(V[(0,)*9][:3])
        o[n]=dict(growth=t[0],fall=t[1],swing=t[2],growth_range=[mn[:,0].min(),mn[:,0].max()],fall_range=[mn[:,1].min(),mn[:,1].max()],taken_out_last=last,put_in_first=first)
    o['start: T-bills and pair']=V[(0,)*9]; o['all nine']=V[(1,)*9]; o['constant size with the rule average']=c[True]; return o
O['Shapley 2020']=shap(s0,A,Z); O['Shapley 2015']=shap(s1,LG,'2025-06-30')
for k in('Shapley 2020','Shapley 2015'):
    print(k); [print(f'  {n:28s}',clean(v)) for n,v in O[k].items()]
    print('  sum growth',sum(v['growth'] for n,v in O[k].items() if isinstance(v,dict)),'sum fall',sum(v['fall'] for v in O[k].values() if isinstance(v,dict)))
save4('a2_shapley',O)
